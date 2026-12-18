import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

G=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(G/"scripts"))
from test_module06 import rec, lock, approval, POLICY
from test_module08 import C
from argocd_generate import build, sequence, apply_assurance, policy_check, live_policy_check
from security_profile import transform
from release_assurance import ROLES, READY, required, digest, verify, window_code, draft
from deployment_verify import component, argo_status, image_match
from release_decision import evaluate


def ts(dt): return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def fixture(bundle, l):
    """Fictional records for verifier tests ONLY. Never publish as live evidence."""
    bundle.mkdir(parents=True,exist_ok=True)
    (bundle/"artifacts").mkdir(exist_ok=True)
    now=datetime.now(timezone.utc).replace(microsecond=0)
    fp="a"*64
    envelope="b"*64
    ids,source=required(l)
    def artifact(k):
        raw=("FICTIONAL UNIT TEST ONLY "+k).encode()
        (bundle/"artifacts"/(k+".txt")).write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()
    report={"schema_version":1,"scope":"live-training-sandbox","source_environment":source,
            "source_revision":"c"*40,"release_sha256":digest(l["release"]),"config_sha256":fp,
            "envelope_sha256":envelope,"observations":{k:{"status":"PASS","observed_at":ts(now-timedelta(hours=1)),
            "artifact_sha256":artifact(k)} for k in ids}}
    approvers={role:"fixture-"+role for role in ROLES}
    policy={"version":1,"role_members":{role:[who] for role,who in approvers.items()}}
    legacy=approval(l,fp)
    legacy["reviewers"]=[approvers["qa_engineer"],approvers["release_manager"]]
    a={"schema_version":1,"decision":"APPROVED","environment":l["environment"],"action":l["change"]["action"],
       "lock_sha256":digest(l),"report_sha256":digest(report),"config_sha256":fp,"change_ticket":legacy["change_ticket"],
       "author":"fixture-author","approvers":approvers,"approved_at":ts(now-timedelta(minutes=5)),
       "window_start":ts(now-timedelta(minutes=2)),"window_end":ts(now+timedelta(hours=1)),
       "readiness":{k:artifact(k) for k in READY},"previous_revision":l["change"]["previous_revision"]}
    return report,a,policy,legacy


class Assurance(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.bundle=Path(self.t.name)/"assurance"
        self.lock=lock("prod")
        self.r,self.a,self.p,self.old=fixture(self.bundle,self.lock)

    def write(self):
        self.a["report_sha256"]=digest(self.r)
        for name,value in (("report",self.r),("authorization",self.a)):
            (self.bundle/(name+".json")).write_text(json.dumps(value))
    def go(self):
        self.write()
        return verify(self.lock,"a"*64,self.bundle,self.p,self.old,"b"*64)

    def test_all_25(self): self.assertEqual(len(self.r["observations"]),25); self.assertEqual(self.go(),self.a)
    def test_qa_dev_gate(self):
        self.lock=lock("qa")
        self.r,self.a,self.p,self.old=fixture(self.bundle,self.lock)
        self.assertEqual(len(self.r["observations"]),12); self.go()
    def test_rollback(self):
        self.lock=lock("dev","rollback")
        self.r,self.a,self.p,self.old=fixture(self.bundle,self.lock)
        self.assertEqual(len(self.r["observations"]),7); self.go()
    def reject(self):
        with self.assertRaises(ValueError): self.go()
    def test_missing(self): del self.r["observations"]["T25"]; self.reject()
    def test_not_run(self): self.r["observations"]["T01"]["status"]="NOT_RUN"; self.reject()
    def test_failed(self): self.r["observations"]["T01"]["status"]="FAIL"; self.reject()
    def test_simulation(self): self.r["scope"]="simulation"; self.reject()
    def test_wrong_upstream(self): self.r["source_environment"]="dev"; self.reject()
    def test_wrong_release(self): self.r["release_sha256"]="f"*64; self.reject()
    def test_wrong_envelope(self): self.r["envelope_sha256"]="f"*64; self.reject()
    def test_wrong_config(self): self.r["config_sha256"]="f"*64; self.reject()
    def test_stale(self): self.r["observations"]["T01"]["observed_at"]="2020-01-01T00:00:00Z"; self.reject()
    def test_future(self): self.r["observations"]["T01"]["observed_at"]="2099-01-01T00:00:00Z"; self.reject()
    def test_tamper(self): (self.bundle/"artifacts/T01.txt").write_text("changed"); self.reject()
    def test_symlink(self):
        p=self.bundle/"artifacts/T01.txt";p.unlink();p.symlink_to(self.bundle/"artifacts/T02.txt");self.reject()
    def test_pending(self): self.a["decision"]="PENDING"; self.reject()
    def test_self_approval(self): self.a["author"]=self.a["approvers"]["product_owner"]; self.reject()
    def test_wrong_role(self): self.a["approvers"]["qa_engineer"]="outsider"; self.reject()
    def test_same_person_roles(self):
        self.a["approvers"]["qa_engineer"]=self.a["approvers"]["sre"]
        self.p["role_members"]["qa_engineer"]=[self.a["approvers"]["sre"]]
        self.reject()
    def test_missing_role(self): del self.a["approvers"]["sre"]; self.reject()
    def test_ticket(self): self.a["change_ticket"]="SIA-999"; self.reject()
    def test_missing_readiness(self): del self.a["readiness"]["rollback_readiness"]; self.reject()
    def test_wrong_revision(self): self.a["previous_revision"]="d"*40; self.reject()
    def test_window_too_long(self): self.a["window_end"]="2099-01-01T00:00:00Z"; self.reject()
    def test_report_digest_mismatch(self):
        self.write();self.a["report_sha256"]="c"*64
        (self.bundle/"authorization.json").write_text(json.dumps(self.a))
        with self.assertRaises(ValueError): verify(self.lock,"a"*64,self.bundle,self.p,self.old,"b"*64)
    def test_window_check_success(self): self.assertEqual(subprocess.run([sys.executable,"-c",window_code(self.go())],capture_output=True).returncode,0)
    def test_window_closed(self):
        a={"window_start":"2020-01-01T00:00:00Z","window_end":"2020-01-01T01:00:00Z"}
        self.assertNotEqual(subprocess.run([sys.executable,"-c",window_code(a)],capture_output=True).returncode,0)
    def test_draft_not_approval(self): self.assertEqual(draft(self.lock,"a"*64,"b"*64)["scope"],"PENDING")
    def test_policy(self): policy_check({**POLICY,"release_assurance":self.p},"prod")
    def test_live_requires_strict_policy(self):
        with self.assertRaises(ValueError): live_policy_check(G,POLICY,"studio-analytics-prod")
        with self.assertRaises(ValueError): live_policy_check(G,POLICY,"studio-analytics-qa")
        live_policy_check(G,{**POLICY,"release_assurance":self.p},"studio-analytics-prod")
        live_policy_check(G,POLICY,"studio-analytics-dev")
    def test_hook_order_and_rollback(self):
        r=rec();l=lock("dev","rollback")
        base=sequence(build(G,"dev",r,"sandbox","committed-lock"),"dev",r)
        secure=transform(base,"dev",C)
        output=apply_assurance(secure,base,"dev",r,l,self.a)
        jobs=[x for x in yaml.safe_load_all(output) if x["kind"]=="Job"]
        self.assertEqual(len(jobs),3)
        job={x["metadata"]["name"]:x for x in jobs}
        self.assertEqual(job["studio-analytics-release-window"]["metadata"]["annotations"]["argocd.argoproj.io/sync-wave"],"-5")
        self.assertNotIn("app.migrate",str(job["studio-analytics-preflight"]))
        self.assertEqual(job["studio-analytics-preflight"]["spec"]["template"]["spec"]["serviceAccountName"],"studio-analytics-hooks")


class Observation(unittest.TestCase):
    def setUp(self):
        self.r=rec();self.env="prod";self.role="api"
        d=list(yaml.safe_load_all(sequence(build(G,self.env,self.r,"sandbox","committed-lock"),self.env,self.r)))
        self.dep=next(x for x in d if x["kind"]=="Deployment" and x["metadata"]["namespace"]=="api")
        self.svc=next(x for x in d if x["kind"]=="Service" and x["metadata"]["namespace"]=="api")
        self.dep["metadata"].update(uid="d",generation=2)
        self.dep["spec"]["replicas"]=2
        self.dep["status"]={k:2 for k in ("replicas","updatedReplicas","readyReplicas","availableReplicas","observedGeneration")}
        self.rs=[{"metadata":{"uid":"r","ownerReferences":[{"uid":"d","controller":True,"kind":"Deployment"}]}}]
        image=self.dep["spec"]["template"]["spec"]["containers"][0]["image"]
        self.pods=[{"metadata":{"namespace":"api","labels":{"app.kubernetes.io/name":"studio-analytics-api"},
            "ownerReferences":[{"uid":"r","kind":"ReplicaSet","controller":True}]},"status":{"phase":"Running","conditions":[{"type":"Ready","status":"True"}],
            "containerStatuses":[{"name":"api","ready":True,"imageID":"docker-pullable://"+image}]}} for _ in range(2)]
        self.ing=[]
    def go(self): return component(self.env,self.role,self.r,self.dep,self.rs,self.pods,self.svc,self.ing)
    def reject(self):
        with self.assertRaises(ValueError): self.go()
    def test_ready(self): self.assertEqual(self.go()["replicas"],2)
    def test_old_replicas(self): self.dep["status"]["updatedReplicas"]=1;self.reject()
    def test_unavailable(self): self.dep["status"]["availableReplicas"]=1;self.reject()
    def test_stale_generation(self): self.dep["status"]["observedGeneration"]=1;self.reject()
    def test_wrong_image(self): self.pods[0]["status"]["containerStatuses"][0]["imageID"]="sha256:"+"f"*64;self.reject()
    def test_unowned(self): self.pods[0]["metadata"]["ownerReferences"]=[];self.reject()
    def test_terminating(self): self.pods[0]["metadata"]["deletionTimestamp"]="now";self.reject()
    def test_ingress(self): self.ing=[{"kind":"Ingress"}];self.reject()
    def test_public_service(self): self.svc["spec"]["type"]="LoadBalancer";self.reject()
    def test_profile_missing(self): self.assertFalse(image_match("sha256:"+"a"*64,"repo@sha256:"+"a"*64))
    def test_argo(self):
        revision="b"*40
        obj={"metadata":{"name":"studio-analytics-prod"},"status":{"sync":{"status":"Synced","revision":revision},"health":{"status":"Healthy"},
            "operationState":{"phase":"Succeeded","syncResult":{"revision":revision},"operation":{"sync":{}}}}}
        self.assertEqual(argo_status(obj,"prod",revision)["revision"],revision)
        obj["status"]["operationState"]["operation"]["sync"]["resources"]=[{"kind":"Deployment"}]
        with self.assertRaises(ValueError): argo_status(obj,"prod",revision)


class Decision(unittest.TestCase):
    def setUp(self):
        self.snap={"release_decision":"PENDING_ALB_TLS_SSO_INTEGRATIONS_MONITORING_REVIEW","environment":"prod","lock_sha256":"a"*64,"observed_at":ts(datetime.now(timezone.utc)-timedelta(hours=2)),
                   "argo":{"sync":"Synced","health":"Healthy","revision":"b"*40},"smoke":{"http":"PASS","profile":"aws-secure"}}
        self.review={"scope":"live-training-sandbox","environment":"prod","lock_sha256":"a"*64,"revision":"b"*40,
            "start":ts(datetime.now(timezone.utc)-timedelta(minutes=45)),"end":ts(datetime.now(timezone.utc)-timedelta(minutes=30)),"target_health":["healthy","healthy"],
            "checks":{k:"PASS" for k in ("target_mapping","https","google_oidc","critical_read_only_integrations","waf","private_backend","cloudwatch_data_complete")},
            "request_count":50,"target_5xx":0,"elb_5xx":0,"max_minute_p95_ms":100,"reference":"FICTIONAL test"}
        self.thresholds={"window_minutes":15,"min_requests":20,"max_target_5xx_ratio":0.01,"max_elb_5xx":0,"max_minute_p95_ms":1000}
    def go(self): return evaluate(self.snap,self.review,self.thresholds)
    def reject(self):
        with self.assertRaises(ValueError): self.go()
    def test_healthy(self): self.assertEqual(self.go()["decision"],"HEALTHY_CANDIDATE")
    def test_local_profile(self): self.snap["smoke"]["profile"]="local-demo";self.reject()
    def test_unhealthy_target(self): self.review["target_health"]=["unhealthy"];self.reject()
    def test_no_traffic(self): self.review["request_count"]=0;self.reject()
    def test_error(self): self.review["target_5xx"]=3;self.reject()
    def test_missing_metric(self): self.review["max_minute_p95_ms"]=None;self.reject()
    def test_latency(self): self.review["max_minute_p95_ms"]=1100;self.reject()
    def test_wrong_lock(self): self.review["lock_sha256"]="f"*64;self.reject()
    def test_cloudwatch_pending(self): self.review["checks"]["cloudwatch_data_complete"]="NOT_RUN";self.reject()
    def test_tls_failed(self): self.review["checks"]["https"]="FAIL";self.reject()
    def test_metric_window_before_observation(self): self.snap["observed_at"]=ts(datetime.now(timezone.utc));self.reject()



# Real disposable Git history, fictional registry records; never calls ECR.
from recovery_plan import plan
from gitops_release import write_lock, new_lock

class Recovery(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.repo=Path(self.tmp.name)/"repo";self.repo.mkdir()
        def git(*a):
            return subprocess.check_output(["git","-C",str(self.repo),*a],text=True,stderr=subprocess.STDOUT).strip()
        self.git=git
        git("init","-b","main");git("config","user.email","fixture@example.invalid");git("config","user.name","Fixture")
        for env in ("dev","qa","prod"):
            f=self.repo/"overlays"/env/"release-lock.json";f.parent.mkdir(parents=True)
            f.write_text(json.dumps({"schema_version":1,"environment":env,"release":None,"change":None}))
        git("add",".");git("commit","-m","bootstrap")
        f=Path(self.tmp.name)/"record.json"
        for index in (1,2):
            r=rec()
            r["version"]=f"v1.0.{index}";r["build_number"]=index
            for role,c in (("frontend","1" if index==1 else "3"),("backend","2" if index==1 else "4")):
                r["images"][role]["digest"]="sha256:"+c*64
            f.write_text(json.dumps(r))
            for env in ("dev","qa","prod"):
                write_lock(self.repo,env,new_lock(self.repo,env,"promote","EVIDENCE:fictional",f if env=="dev" else None))
                git("add",".");git("commit","-m",f"fixture {env} {index}")
            if index==1:self.old=git("rev-parse","HEAD")
        self.review={"incident":"SIA-99","category":"application","previous_revision":self.old,"promotion_frozen":True,
            "db_compatibility":"VERIFIED_COMPATIBLE","previous_release_approved":True,"digests_retained":True,"evidence_ref":"EVIDENCE:fictional"}
    def test_history(self):
        result=plan(self.repo,"prod",self.review)
        self.assertEqual(result["images"]["frontend"]["digest"],"sha256:"+"1"*64)
        self.assertEqual(self.git("status","--porcelain"),"")
    def test_incompatible(self):
        self.review["db_compatibility"]="INCOMPATIBLE"
        with self.assertRaises(ValueError):plan(self.repo,"prod",self.review)
    def test_previous_not_retained(self):
        self.review["digests_retained"]=False
        with self.assertRaises(ValueError):plan(self.repo,"prod",self.review)
    def test_freeze_required(self):
        self.review["promotion_frozen"]=False
        with self.assertRaises(ValueError):plan(self.repo,"prod",self.review)
    def test_other_recovery_paths(self):
        for category in ("configuration","database-migration","external-service"):
            self.review["category"]=category
            self.assertEqual(plan(self.repo,"prod",self.review)["gitops_rollback"],"NOT_AUTHORIZED")
if __name__=="__main__": unittest.main()
