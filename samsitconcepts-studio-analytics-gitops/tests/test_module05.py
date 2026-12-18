import copy,hashlib,io,json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import yaml
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from render_overlay import fixture,read_record,build,expected_ref,check_registry_scope,verify_m04
from validate_render import validate_manifest
from gitops_release import new_lock,write_lock,read_lock
from validate_gitops_change import validate_change
from smoke_dev import smoke

HAS=bool(shutil.which("kustomize"))
@unittest.skipUnless(HAS,"Install approved Kustomize for actual render tests")
class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=fixture()
        cls.raw={e:build(ROOT,e,cls.r,"preview","fixture-uninitialized") for e in ("dev","qa","prod")}
    def mutate(self,kind,name,fn,env="dev"):
        docs=[d for d in yaml.safe_load_all(self.raw[env]) if d is not None]
        d=next(d for d in docs if d["kind"]==kind and d["metadata"]["name"]==name)
        fn(d);return yaml.safe_dump_all(docs)
    def rejected(self,raw,env="dev"):
        with self.assertRaises((ValueError,KeyError,TypeError)):validate_manifest(raw,env,self.r)
    def test_three_actual_renders(self):
        for e,count in [("dev",21),("qa",20),("prod",20)]:
            self.assertEqual(validate_manifest(self.raw[e],e,self.r)["objects"],count)
    def test_same_immutable_pair(self):
        for raw in self.raw.values():
            for c in ("frontend","backend"):self.assertIn(expected_ref(self.r,c),raw)
    def test_reproducible_render(self):
        self.assertEqual(self.raw["dev"],build(ROOT,"dev",self.r,"preview","fixture-uninitialized"))
    def test_direct_build_blocked(self):
        r=subprocess.run(["kustomize","build",str(ROOT/"overlays/dev")],capture_output=True)
        self.assertNotEqual(r.returncode,0)
    def test_no_tracked_generated_patch(self):
        self.assertFalse(any(ROOT.glob("overlays/*/generated-release")))
    def test_no_hpa_replica_pin(self):
        self.assertNotIn("replicas:",self.raw["dev"])
    def test_mutable_tag(self):
        self.rejected(self.mutate("Deployment","studio-analytics-api",lambda d:d["spec"]["template"]["spec"]["containers"][0].update(image="backend:latest")))
    def test_wrong_digest(self):
        self.rejected(self.mutate("Deployment","studio-analytics-api",lambda d:d["spec"]["template"]["spec"]["containers"][0].update(image="repo@sha256:"+"1"*64)))
    def test_backend_loadbalancer(self):
        self.rejected(self.mutate("Service","studio-analytics-api",lambda d:d["spec"].update(type="LoadBalancer")))
    def test_backend_external_ip(self):
        self.rejected(self.mutate("Service","studio-analytics-api",lambda d:d["spec"].update(externalIPs=["192.0.2.1"])))
    def test_namespace_cross(self):
        self.rejected(self.mutate("Service","studio-analytics-api",lambda d:d["metadata"].update(namespace="api")))
    def test_allow_all_network(self):
        self.rejected(self.mutate("NetworkPolicy","api-from-ui",lambda d:d["spec"].update(ingress=[{}])))
    def test_cross_environment_network(self):
        self.rejected(self.mutate("NetworkPolicy","ui-to-api",lambda d:d["spec"]["egress"][0]["to"][0]["namespaceSelector"]["matchLabels"].update({"kubernetes.io/metadata.name":"api-qa"})))
    def test_public_ingress(self):
        self.rejected(self.raw["dev"]+"\n---\napiVersion: networking.k8s.io/v1\nkind: Ingress\nmetadata:\n  name: unsafe\n  namespace: api-dev\n")
    def test_embedded_secret(self):
        self.rejected(self.raw["dev"]+"\n---\napiVersion: v1\nkind: Secret\nmetadata:\n  name: trial\n  namespace: api-dev\n")
    def test_root_escalation(self):
        self.rejected(self.mutate("Deployment","studio-analytics-api",lambda d:d["spec"]["template"]["spec"]["containers"][0]["securityContext"].update(runAsNonRoot=False)))
    def test_probe_missing(self):
        self.rejected(self.mutate("Deployment","studio-analytics-ui",lambda d:d["spec"]["template"]["spec"]["containers"][0].pop("readinessProbe")))
    def test_pdb_invalid(self):
        self.rejected(self.mutate("PodDisruptionBudget","studio-analytics-api",lambda d:d["spec"].update(minAvailable=3)))
    def test_injected_env(self):
        self.rejected(self.mutate("Deployment","studio-analytics-ui",lambda d:d["spec"]["template"]["spec"]["containers"][0].update(env=[{"name":"INTERNAL_API_URL","value":"http://example.invalid"}])))
    def test_host_network(self):
        self.rejected(self.mutate("Deployment","studio-analytics-api",lambda d:d["spec"]["template"]["spec"].update(hostNetwork=True)))
    def test_extra_policy(self):
        docs=list(yaml.safe_load_all(self.raw["dev"]));extra=copy.deepcopy(next(x for x in docs if x["kind"]=="NetworkPolicy"));extra["metadata"]["name"]="extra-bypass"
        self.rejected(yaml.safe_dump_all(docs+[extra]))
    def test_hpa_replica_pin(self):
        self.rejected(self.mutate("Deployment","studio-analytics-api",lambda d:d["spec"].update(replicas=1)))
    def test_classification_change(self):
        self.rejected(self.mutate("Deployment","studio-analytics-ui",lambda d:d["metadata"]["annotations"].update({"studio-analytics/render-mode":"sandbox"})))

class GuardTests(unittest.TestCase):
    def record(self):
        r=fixture();r["artifact_mode"]="registry-reference"
        for c,d in [("frontend","1"),("backend","2")]:r["images"][c]={"repository":f"111111111111.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-fixture-{c}","digest":"sha256:"+d*64}
        return r
    def test_uninitialized_preview(self):
        r,o=read_record(ROOT,"dev","preview")
        # Default exercise repo ships empty locks; no silent release if initialized.
        self.assertIn(o,("fixture-uninitialized","committed-lock"))
    def test_uninitialized_sandbox(self):
        with tempfile.TemporaryDirectory() as t:
            repo=Path(t);(repo/"overlays/dev").mkdir(parents=True);(repo/"overlays/dev/release-lock.json").write_text('{"schema_version":1,"environment":"dev","release":null,"change":null}')
            with self.assertRaises(ValueError):read_record(repo,"dev","sandbox")
    def test_sim_blocked(self):
        with self.assertRaises(ValueError):check_registry_scope(fixture(),"111111111111","studio-analytics-fixture")
    def test_scope_pass(self):self.assertTrue(check_registry_scope(self.record(),"111111111111","studio-analytics-fixture"))
    def test_scope_wrong_account(self):
        with self.assertRaises(ValueError):check_registry_scope(self.record(),"222222222222","studio-analytics-fixture")
    def test_scope_wrong_prefix(self):
        with self.assertRaises(ValueError):check_registry_scope(self.record(),"111111111111","studio-analytics-other")
    def test_scope_placeholder(self):
        with self.assertRaises(ValueError):check_registry_scope(self.record(),"000000000000","studio-analytics-fixture")
    def test_missing_envelope(self):
        with self.assertRaises(ValueError):verify_m04(ROOT,"dev",self.record(),None,None,None)
    def test_mismatched_signed_record(self):
        with tempfile.TemporaryDirectory() as t:
            folder=Path(t);(folder/"scripts").mkdir();(folder/"scripts/security_gate.py").write_text("raise SystemExit(0)")
            (folder/"release.json").write_text(json.dumps(fixture()))
            with self.assertRaisesRegex(ValueError,"differs"):verify_m04(ROOT,"dev",self.record(),folder,folder,"a"*64)

class SmokeTests(unittest.TestCase):
    def run_smoke(self,change=None):
        r=fixture();payload={"/health/startup":{"status":"ok"},"/health/live":{"status":"ok"},"/health/ready":{"status":"ready"},"/health/dependencies":{"status":"ready","api":"ready"},"/version":{"version":"0.5.0","git_commit":r["source_commit"],"build_number":501},"/":"API connected SYN-1001"}
        if change:change(payload)
        class Reply(io.BytesIO):
            status=200
        class Opener:
            def open(self,url,timeout):
                assert url.startswith("http://127.0.0.1:13000")
                d=payload[url.split(":13000",1)[1]]
                return Reply((d if isinstance(d,str) else json.dumps(d)).encode())
        return smoke(13000,r,Opener())
    def test_smoke_positive(self):self.assertEqual(self.run_smoke()["status"],"PASS")
    def test_smoke_backend_failure(self):
        with self.assertRaises(ValueError):self.run_smoke(lambda p:p["/health/dependencies"].update(api="unavailable"))
    def test_smoke_wrong_version(self):
        with self.assertRaises(ValueError):self.run_smoke(lambda p:p["/version"].update(version="old"))
    def test_smoke_no_dashboard(self):
        with self.assertRaises(ValueError):self.run_smoke(lambda p:p.update({"/":"API unavailable"}))
    def test_smoke_invalid_port(self):
        with self.assertRaises(ValueError):smoke(80,fixture())

@unittest.skipUnless(HAS,"Install Kustomize")
class PromotionIntegration(unittest.TestCase):
    def test_locks_render_promote_and_rollback(self):
        with tempfile.TemporaryDirectory() as t:
            tmp=Path(t);repo=tmp/"repo";repo.mkdir()
            for d in ("base","overlays"):shutil.copytree(ROOT/d,repo/d)
            for e in ("dev","qa","prod"):
                (repo/f"overlays/{e}/release-lock.json").write_text(json.dumps({"schema_version":1,"environment":e,"release":None,"change":None}))
            def git(*args):return subprocess.check_output(["git","-C",str(repo),*args],text=True,stderr=subprocess.STDOUT).strip()
            git("init","-b","main");git("config","user.name","Training");git("config","user.email","training@example.invalid")
            git("add",".");git("commit","-m","SIA-16: bootstrap")
            record=fixture();external=tmp/"release.json";external.write_text(json.dumps(record))
            for e in ("dev","qa","prod"):
                base=git("rev-parse","HEAD")
                lock=new_lock(repo,e,"promote","SIM:lab16",external if e=="dev" else None)
                write_lock(repo,e,lock);git("add",".");git("commit","-m","SIA-16: promote "+e)
                head=git("rev-parse","HEAD");validate_change(repo,"promotion/SIA-16-lab","main",head,base)
                r,o=read_record(repo,e,"preview")
                self.assertEqual(r,record);validate_manifest(build(repo,e,r,"preview",o),e,r)
                if e=="dev":old=head
            other=copy.deepcopy(record);other["version"]="v0.5.1";other["build_number"]=502
            from release_contract import simulated_digest
            for c in ("frontend","backend"):other["images"][c]["digest"]=simulated_digest(other["source_commit"],502,c)
            external.write_text(json.dumps(other));base=git("rev-parse","HEAD")
            write_lock(repo,"dev",new_lock(repo,"dev","promote","SIM:new",external));git("add",".");git("commit","-m","SIA-16: new DEV");head=git("rev-parse","HEAD")
            validate_change(repo,"promotion/SIA-16-new","main",head,base)
            write_lock(repo,"dev",new_lock(repo,"dev","rollback","SIM:rollback",revision=old));git("add",".");git("commit","-m","SIA-16: rollback DEV")
            validate_change(repo,"rollback/SIA-16-lab","main",git("rev-parse","HEAD"),head)
            self.assertEqual(read_lock(repo,"dev")["release"],record)
            r,o=read_record(repo,"dev","preview");validate_manifest(build(repo,"dev",r,"preview",o),"dev",r)
            self.assertEqual(git("status","--porcelain"),"")
