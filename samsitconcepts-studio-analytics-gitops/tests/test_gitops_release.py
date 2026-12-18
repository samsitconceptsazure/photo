import json,sys,tempfile,unittest,subprocess,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from gitops_release import new_lock,write_lock,read_lock,check_all,path
from validate_gitops_change import validate_change
from release_contract import COMPONENTS,PLACEHOLDER,simulated_digest

class GitOpsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);root=Path(self.tmp.name);self.repo=root/"gitops";self.repo.mkdir();self.external=root/"release.json"
        self.git("init","-b","main");self.git("config","user.name","Training");self.git("config","user.email","training@example.invalid")
        for env in ("dev","qa","prod"):
            f=self.repo/path(env);f.parent.mkdir(parents=True);f.write_text(json.dumps({"schema_version":1,"environment":env,"release":None,"change":None}))
        self.initial=self.commit("SIA-8: bootstrap")
        self.rec=self.record(101)
        self.external.write_text(json.dumps(self.rec))
    def git(self,*args):return subprocess.check_output(["git","-C",str(self.repo),*args],text=True,stderr=subprocess.STDOUT).strip()
    def commit(self,message="SIA-8: propose lock"):
        self.git("add",".");self.git("commit","-m",message);return self.git("rev-parse","HEAD")
    def sha(self):return self.git("rev-parse","HEAD")
    def record(self,n):
        sha="a"*40
        return {"schema_version":1,"version":f"v0.1.{n-100}","source_commit":sha,"issue":"SIA-7","pull_request":10,"build_number":n,"source_repository":"training/studio-analytics","created_at":"2026-12-17T01:00:00Z","artifact_mode":"simulation","images":{c:{"repository":f"{PLACEHOLDER}/studio-analytics-{c}","digest":simulated_digest(sha,n,c)} for c in COMPONENTS}}
    def propose(self,env,record=None,action="promote",revision=None,branch=None,evidence="SIM:test-evidence"):
        b=self.sha()
        obj=new_lock(self.repo,env,action,evidence,record,revision)
        write_lock(self.repo,env,obj);s=self.commit()
        result=validate_change(self.repo,branch or f"{'rollback' if action=='rollback' else 'promotion'}/SIA-8-test","main",s,b)
        return s,obj,result
    def through_prod(self):
        self.propose("dev",self.external);self.propose("qa");return self.propose("prod")[0]
    def test_initial_uninitialized(self):
        self.assertTrue(all(v["release"] is None for v in check_all(self.repo).values()))
    def test_exact_promotion(self):
        self.through_prod()
        self.assertEqual([v["release"] for v in check_all(self.repo).values()],[self.rec]*3)
    def test_m03_registry_reference_fixture_end_to_end(self):
        # Fictional syntactic fixture only; no real ECR query or promotion authorization.
        record=copy.deepcopy(self.rec)
        record["artifact_mode"]="registry-reference"
        for c,d in zip(COMPONENTS,("1","2")):
            record["images"][c]={"repository":f"111111111111.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-fixture-{c}",
                                 "digest":"sha256:"+d*64}
        self.external.write_text(json.dumps(record))
        for env in ("dev","qa","prod"):
            self.propose(env,self.external if env=="dev" else None,evidence="EVIDENCE:fictional-test-fixture")
        self.assertTrue(all(v["release"]==record for v in check_all(self.repo).values()))
    def test_skip_dev_denied(self):
        with self.assertRaisesRegex(ValueError,"Upstream not initialized"):new_lock(self.repo,"qa","promote","SIM:test")
    def test_supplied_qa_release_denied(self):
        with self.assertRaisesRegex(ValueError,"copy upstream"):new_lock(self.repo,"qa","promote","SIM:test",self.external)
    def test_evidence_mode_denied(self):
        with self.assertRaisesRegex(ValueError,"mode mismatch"):new_lock(self.repo,"dev","promote","EVIDENCE:test",self.external)
    def test_tamper_qa(self):
        self.propose("dev",self.external);b=self.sha()
        obj=new_lock(self.repo,"qa","promote","SIM:test");obj["release"]=self.record(102)
        write_lock(self.repo,"qa",obj);s=self.commit()
        with self.assertRaisesRegex(ValueError,"exact upstream"):validate_change(self.repo,"promotion/SIA-8-qa","main",s,b)
    def test_multi_env_change_denied(self):
        obj=new_lock(self.repo,"dev","promote","SIM:test",self.external);write_lock(self.repo,"dev",obj)
        (self.repo/"unrelated.txt").write_text("not allowed"); s=self.commit()
        with self.assertRaisesRegex(ValueError,"exactly one"):validate_change(self.repo,"promotion/SIA-8-dev","main",s,self.initial)
    def test_feature_cannot_change_lock(self):
        obj=new_lock(self.repo,"dev","promote","SIM:test",self.external);write_lock(self.repo,"dev",obj);s=self.commit()
        with self.assertRaisesRegex(ValueError,"Only promotion"):validate_change(self.repo,"feature/SIA-8-dev","main",s,self.initial)
    def test_prior_release_rollback(self):
        oldprod=self.through_prod()
        self.external.write_text(json.dumps(self.record(102)))
        self.through_prod()
        self.propose("prod",action="rollback",revision=oldprod)
        self.assertEqual(read_lock(self.repo,"prod")["release"],self.rec)
        self.assertEqual(read_lock(self.repo,"qa")["release"],self.record(102))
    def test_rollback_uninitialized_denied(self):
        self.through_prod()
        with self.assertRaisesRegex(ValueError,"uninitialized"):new_lock(self.repo,"prod","rollback","SIM:test",revision=self.initial)
    def test_rollback_current_revision_denied(self):
        self.through_prod()
        with self.assertRaisesRegex(ValueError,"older ancestor"):new_lock(self.repo,"prod","rollback","SIM:test",revision=self.sha())
    def test_rollback_tampered_prior_denied(self):
        old=self.through_prod();self.external.write_text(json.dumps(self.record(102)));self.through_prod();b=self.sha()
        obj=new_lock(self.repo,"prod","rollback","SIM:test",revision=old);obj["release"]=self.record(103)
        write_lock(self.repo,"prod",obj);s=self.commit()
        with self.assertRaisesRegex(ValueError,"does not match"):validate_change(self.repo,"rollback/SIA-8-prod","main",s,b)
    def test_noop_denied(self):
        self.propose("dev",self.external)
        with self.assertRaisesRegex(ValueError,"No release change"):new_lock(self.repo,"dev","promote","SIM:test",self.external)
if __name__=="__main__":unittest.main()
