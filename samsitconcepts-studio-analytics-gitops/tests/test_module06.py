import copy,json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import yaml
G=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(G/"scripts"))
from argocd_generate import *
from argocd_admin_bundle import *
from render_overlay import fixture
from approval_draft import draft
from prepare_cmp_context import prepare

def rec():
    r=fixture();r["artifact_mode"]="registry-reference"
    for c,d in [("frontend","1"),("backend","2")]:r["images"][c]={"repository":f"111111111111.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-fixture-{c}","digest":"sha256:"+d*64}
    return r
POLICY={"schema_version":1,"scope":"dedicated-training-sandbox","sandbox_account":"111111111111","ecr_prefix":"studio-analytics-fixture","public_key_sha256":"a"*64,"enabled_environments":["dev","qa","prod"]}
REPO="https://bitbucket.org/fictional/samsitconcepts-studio-analytics-gitops.git"
IMAGE="111111111111.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-fixture-cmp@sha256:"+"f"*64

def lock(env="qa",action="promote"):
    return {"schema_version":1,"environment":env,"release":rec(),"change":{"action":action,"source":"history" if action=="rollback" else {"dev":"app","qa":"dev","prod":"qa"}[env],"previous_revision":"b"*40 if action=="rollback" else None,"evidence_ref":"EVIDENCE:example-ticket"}}
def approval(l,fingerprint="a"*64):
    return {"schema_version":1,"environment":l["environment"],"decision":"APPROVED","lock_sha256":digest(l),"config_sha256":fingerprint,"change_ticket":"SIA-23","evidence_ref":l["change"]["evidence_ref"],"upstream_validation":"RECOVERY_REVIEW" if l["change"]["action"]=="rollback" else ("DEV_SMOKE_PASS" if l["environment"]=="qa" else "QA_REGRESSION_PASS"),"reviewers":["fixture-qa","fixture-release"]}
class ApprovalTests(unittest.TestCase):
    def test_qa_approval(self):approval_check(lock(),"qa","a"*64,approval(lock()))
    def test_prod_approval(self):approval_check(lock("prod"),"prod","a"*64,approval(lock("prod")))
    def test_rollback_approval(self):approval_check(lock("dev","rollback"),"dev","a"*64,approval(lock("dev","rollback")))
    def reject(self,key,value):
        a=approval(lock());a[key]=value
        with self.assertRaises(ValueError):approval_check(lock(),"qa","a"*64,a)
    def test_wrong_lock(self):self.reject("lock_sha256","b"*64)
    def test_wrong_bundle(self):self.reject("config_sha256","b"*64)
    def test_missing_approval(self):self.reject("decision","PENDING")
    def test_wrong_environment(self):self.reject("environment","prod")
    def test_same_reviewer(self):self.reject("reviewers",["same","same"])
    def test_empty_reviewers(self):self.reject("reviewers",[])
    def test_wrong_upstream(self):self.reject("upstream_validation","QA_REGRESSION_PASS")
    def test_wrong_evidence(self):self.reject("evidence_ref","EVIDENCE:other")
    def test_bad_ticket(self):self.reject("change_ticket","not a ticket")
class AdminTests(unittest.TestCase):
    def test_valid_params(self):verify_inputs(REPO,IMAGE,"evidence-pvc",POLICY,"studio-readers","studio-releasers",list(ENVS))
    def test_mutable_cmp(self):
        with self.assertRaises(ValueError):verify_inputs(REPO,IMAGE.split("@")[0]+":latest","evidence-pvc",POLICY,"read","release",list(ENVS))
    def test_repo_credentials(self):
        with self.assertRaises(ValueError):verify_inputs("https://user:secret@bitbucket.org/fictional/samsitconcepts-studio-analytics-gitops",IMAGE,"evidence-pvc",POLICY,"read","release",list(ENVS))
    def test_wrong_account(self):
        with self.assertRaises(ValueError):verify_inputs(REPO,IMAGE.replace("111111111111","222222222222"),"evidence-pvc",POLICY,"read","release",list(ENVS))
    def test_prod_skip_qa(self):
        with self.assertRaises(ValueError):verify_inputs(REPO,IMAGE,"evidence-pvc",POLICY,"read","release",["dev","prod"])
    def test_groups(self):
        with self.assertRaises(ValueError):verify_inputs(REPO,IMAGE,"evidence-pvc",POLICY,"same","same",list(ENVS))
    def test_projects_restrict(self):
        for e in ENVS:
            p=project(e,REPO,"read","release")["spec"]
            self.assertEqual(p["sourceRepos"],[REPO])
            self.assertEqual({v["namespace"] for v in p["destinations"]},{ns(e,"ui"),ns(e,"api")})
            self.assertEqual(p["clusterResourceBlacklist"],[{"group":"*","kind":"*"}])
            self.assertNotIn("Secret",{x["kind"] for x in p["namespaceResourceWhitelist"]})
            self.assertFalse(any(", override," in q or ", update," in q or ", delete," in q for r in p["roles"] for q in r["policies"]))
    def test_auto_dev_only(self):
        for e in ENVS:
            a=application(e,REPO)["spec"]
            self.assertEqual("automated" in a["syncPolicy"],e=="dev")
            if e=="dev":self.assertEqual(a["syncPolicy"]["automated"],{"prune":False,"selfHeal":True,"allowEmpty":False})
            self.assertIn("FailOnSharedResource=true",a["syncPolicy"]["syncOptions"])
            self.assertEqual(a["ignoreDifferences"][0]["jsonPointers"],["/spec/replicas"])
            self.assertEqual(a["source"]["plugin"]["name"],"studio-lock-v1")
    def test_bootstrap_hooks(self):
        for e in ENVS:
            objs=bootstrap(e);self.assertEqual(len(objs),7)
            self.assertEqual(len([x for x in objs if x["kind"]=="ServiceAccount"]),2)
            self.assertTrue(all(not x.get("automountServiceAccountToken") for x in objs if x["kind"]=="ServiceAccount"))
    def test_patch(self):
        c=repo_patch(IMAGE,"evidence-pvc")["spec"]["template"]["spec"]["containers"][0]
        self.assertEqual(c["command"],["/var/run/argocd/argocd-cmp-server"])
        self.assertEqual(c["securityContext"]["runAsUser"],999)
        self.assertTrue(next(x for x in c["volumeMounts"] if x["name"]=="studio-cmp-evidence")["readOnly"])
        self.assertTrue(c["securityContext"]["readOnlyRootFilesystem"])
    def test_admin_generation(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"out";render(out,REPO,IMAGE,"evidence-pvc",POLICY,"read","release",list(ENVS))
            self.assertTrue((out/"application-prod.yaml").exists())
            self.assertNotIn("Secret",{d["kind"] for d in yaml.safe_load_all((out/"platform-prerequisites.yaml").read_text())})
    def test_disabled(self):
        p=copy.deepcopy(POLICY);p["enabled_environments"]=["dev"]
        with self.assertRaises(ValueError):policy_check(p,"prod")
    def test_wrong_scope(self):
        p=copy.deepcopy(POLICY);p["scope"]="production"
        with self.assertRaises(ValueError):policy_check(p,"dev")
class RenderTests(unittest.TestCase):
    def test_sequence_actual_kustomize(self):
        for e in ENVS:
            r=rec();raw=build(G,e,r,"sandbox","committed-lock")
            objs=list(yaml.safe_load_all(sequence(raw,e,r)))
            self.assertEqual(len(objs),21 if e=="dev" else 20)
            self.assertFalse(any(x["kind"]=="Namespace" for x in objs))
            dep=[x for x in objs if x["kind"]=="Deployment"]
            self.assertEqual({x["metadata"]["namespace"]:x["metadata"]["annotations"]["argocd.argoproj.io/sync-wave"] for x in dep},{ns(e,"api"):"0",ns(e,"ui"):"1"})
            jobs=[x for x in objs if x["kind"]=="Job"]
            self.assertEqual({x["metadata"]["annotations"]["argocd.argoproj.io/hook"] for x in jobs},{"PreSync","PostSync"})
            for o in jobs:
                pod=o["spec"]["template"]["spec"];c=pod["containers"][0]
                self.assertEqual(c["image"],expected_ref(r,"backend"))
                self.assertEqual(pod["serviceAccountName"],"studio-analytics-hooks")
                self.assertFalse(pod["automountServiceAccountToken"])
                self.assertEqual(o["spec"]["backoffLimit"],0)
                self.assertTrue(c["securityContext"]["readOnlyRootFilesystem"])
                compile(c["command"][-1],"hook","exec")
    def test_pre_hook_run(self):
        import subprocess
        r=rec();pre,_=prereq_and_smoke_scripts("dev",r)
        env={**os.environ,"GIT_COMMIT":r["source_commit"],"APP_VERSION":r["version"][1:],"BUILD_NUMBER":str(r["build_number"])}
        self.assertEqual(subprocess.run([sys.executable,"-c",pre],env=env,capture_output=True).returncode,0)
        env["GIT_COMMIT"]="bad"
        self.assertNotEqual(subprocess.run([sys.executable,"-c",pre],env=env,capture_output=True).returncode,0)
    def test_bad_application(self):
        with self.assertRaises(ValueError):generate(G,G,Path("/none"),POLICY,"arbitrary-app")
    def test_empty_lock(self):
        with self.assertRaisesRegex(ValueError,"Uninitialized"):generate(G,G,Path("/none"),POLICY,"studio-analytics-dev")
    def test_config_tamper(self):
        import shutil
        with tempfile.TemporaryDirectory() as t:
            repo=Path(t)
            for d in ("base","overlays","runtime_security"):shutil.copytree(G/d,repo/d)
            f=repo/"base/backend/deployment.yaml";f.write_text(f.read_text()+"\n# changed")
            with self.assertRaisesRegex(ValueError,"Config differs"):generate(repo,G,Path("/none"),POLICY,"studio-analytics-dev")
    def test_source_symlink(self):
        import shutil
        with tempfile.TemporaryDirectory() as t:
            repo=Path(t)
            for d in ("base","overlays","runtime_security"):shutil.copytree(G/d,repo/d)
            (repo/"base/link.yaml").symlink_to("/etc/passwd")
            with self.assertRaisesRegex(ValueError,"Symlink"):manifest_files(repo)
    def test_guarded_image_scope(self):
        with self.assertRaises(ValueError):check_registry_scope(rec(),"222222222222","studio-analytics-fixture")
    def test_missing_evidence(self):
        import shutil
        with tempfile.TemporaryDirectory() as t:
            repo=Path(t)
            for d in ("base","overlays","runtime_security"):shutil.copytree(G/d,repo/d)
            (repo/"overlays/qa/release-lock.json").write_text(json.dumps(lock()))
            with self.assertRaisesRegex(ValueError,"evidence unavailable"):generate(repo,G,repo/"store",POLICY,"studio-analytics-qa")
    def test_draft_pending(self):
        import shutil
        with tempfile.TemporaryDirectory() as t:
            repo=Path(t)
            for d in ("base","overlays","runtime_security"):shutil.copytree(G/d,repo/d)
            (repo/"overlays/qa/release-lock.json").write_text(json.dumps(lock()))
            a=draft(repo,G,"qa","SIA-23")
            self.assertEqual(a["decision"],"PENDING")
            with self.assertRaises(ValueError):approval_check(lock(),"qa",config_fingerprint(G),a)

class DriftTests(unittest.TestCase):
    def test_selected_drift_detection(self):
        from drift_compare import compare
        r=rec();raw=build(G,"dev",r,"sandbox","committed-lock")
        live=next(x for x in yaml.safe_load_all(raw) if x["kind"]=="Deployment" and x["metadata"]["namespace"]=="ui-dev")
        self.assertEqual(compare(raw,live,"dev","ui")["comparison"],"MATCH")
        live["spec"]["replicas"]=3
        self.assertEqual(compare(raw,live,"dev","ui")["comparison"],"MATCH")
        live["metadata"]["annotations"]["studio-analytics/release-version"]="altered"
        self.assertEqual(compare(raw,live,"dev","ui")["comparison"],"DRIFT")
        live["metadata"]["namespace"]="ui-qa"
        with self.assertRaises(ValueError):compare(raw,live,"dev","ui")
    def test_post_hook_positive_and_negative(self):
        from unittest.mock import MagicMock
        r=rec();_,post=prereq_and_smoke_scripts("dev",r)
        def fake(bad=False):
            class Response:
                status=200
                def __init__(self,url):self.url=url
                def __enter__(self):return self
                def __exit__(self,*a):pass
                def read(self,*a):
                    if self.url.endswith("/health/dependencies"):return json.dumps({"status":"degraded" if bad else "ready","api":"unavailable" if bad else "ready"}).encode()
                    if self.url.endswith("/version"):return json.dumps({"git_commit":r["source_commit"],"version":r["version"][1:],"build_number":r["build_number"]}).encode()
                    if self.url.endswith("/"):return b"API connected SYN-1001"
                    return b'{"status":"ready"}'
            op=MagicMock();op.open.side_effect=lambda url,timeout:Response(url);return op
        with patch("urllib.request.build_opener",return_value=fake()):exec(post,{})
        with patch("urllib.request.build_opener",return_value=fake(True)):
            with self.assertRaises(RuntimeError):exec(post,{})
if __name__=="__main__":unittest.main()
