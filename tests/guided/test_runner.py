"""Safety and state-machine tests; mocks never touch actual cloud/repositories."""
import json,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts/guided"))
import runner as r

def args(**kw):
    return SimpleNamespace(**{**dict(docker=False,postgres=False,restart=False,record_external=None,stage=None,install_deps=False),**kw})
class OrchestratorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.state=self.root/".guided-state";self.state.mkdir()
        self.events=[]
        self.patches=[patch.object(r,"ROOT",self.root),patch.object(r,"STATE",self.state),
                      patch.object(r,"source_hash",return_value="f"*64),patch.object(r,"phase",side_effect=self.phase)]
        for p in self.patches:p.start()
    def tearDown(self):
        for p in reversed(self.patches):p.stop()
        self.tmp.cleanup()
    def phase(self,n,st,log,path,a):
        self.events.append((n,st));log.write_text("actual unit-test fixture stage "+st)
    def run_dir(self,n):
        return r.runpath(n,r.read(r.active(n))["run_id"])
    def test_out_of_order_project(self):
        with self.assertRaises(r.Blocked):r.execute(2,args())
        self.assertFalse(self.events)
    def test_out_of_order_stage(self):
        with self.assertRaises(r.Blocked):r.execute(1,args(stage="implement"))
        self.assertFalse(self.events)
        r.execute(1,args(stage="preflight"));self.assertEqual(self.events,[(1,"preflight")])
    def test_complete_and_idempotent(self):
        r.execute(1,args());self.assertEqual(len(self.events),6)
        cp=self.run_dir(1)/"checkpoint.json";self.assertEqual(r.read(cp)["status"],"LOCAL_COMPLETE_EXTERNAL_PENDING")
        r.execute(1,args());self.assertEqual(len(self.events),6)
        r.execute(2,args());self.assertEqual(r.read(self.run_dir(2)/"checkpoint.json")["predecessor"],r.sha(cp))
    def test_resume_after_failure(self):
        original=self.phase
        def broken(n,st,log,path,a):
            if st=="validate":raise r.Blocked("fixture failure")
            original(n,st,log,path,a)
        with patch.object(r,"phase",side_effect=broken):
            with self.assertRaises(r.Blocked):r.execute(1,args())
        self.assertFalse((self.run_dir(1)/"checkpoint.json").exists())
        self.assertEqual(r.read(self.run_dir(1)/"progress.json")["done"],list(r.STAGES[:3]))
        r.execute(1,args());self.assertEqual(self.events,[(1,s) for s in r.STAGES])
    def test_evidence_tamper(self):
        r.execute(1,args());(self.run_dir(1)/"validate.log").write_text("corrupted")
        with self.assertRaises(r.Blocked):r.execute(2,args())
    def test_stale_chain_after_restart(self):
        r.execute(1,args());r.execute(2,args());old=self.run_dir(1)
        r.execute(1,args(restart=True));self.assertTrue(old.exists())
        with self.assertRaises(r.Blocked):r.execute(3,args())
        r.execute(2,args(restart=True));r.execute(3,args())
        self.assertTrue((self.run_dir(3)/"checkpoint.json").exists())
    def test_source_change_midrun(self):
        r.execute(1,args(stage="preflight"))
        with patch.object(r,"source_hash",return_value="e"*64):
            with self.assertRaises(r.Blocked):r.execute(1,args())
    def test_option_change_midrun(self):
        r.execute(1,args());r.execute(2,args());r.execute(3,args(stage="preflight",docker=True))
        with self.assertRaises(r.Blocked):r.execute(3,args())
    def test_external_is_attested_not_verified(self):
        r.execute(1,args());cp=self.run_dir(1)/"checkpoint.json";d=self.root/"declaration.json"
        data={"module":1,"scope":"isolated-sandbox","local_checkpoint_sha256":r.sha(cp),"reviewer":"fixture-reviewer","approval_ref":"TEST-123","labs":[{"lab":f"LAB-{i:02d}","status":"REVIEWED","evidence_ref":"FIXTURE-REF"} for i in range(1,5)]}
        r.atomic(d,data);r.external_record(1,cp,d)
        record=r.read(cp.parent/"external-review.json")
        self.assertIn("NOT_INDEPENDENTLY_VERIFIED",record["classification"])
        self.assertEqual(r.read(cp)["status"],"LOCAL_COMPLETE_EXTERNAL_PENDING")
    def test_external_rejects_missing_and_stale(self):
        r.execute(1,args());cp=self.run_dir(1)/"checkpoint.json";d=self.root/"declaration.json"
        data={"module":1,"scope":"isolated-sandbox","local_checkpoint_sha256":"bad","reviewer":"review","approval_ref":"ABC","labs":[]}
        r.atomic(d,data)
        with self.assertRaises(r.Blocked):r.external_record(1,cp,d)
        self.assertFalse((cp.parent/"external-review.json").exists())
    def test_symlink_stage_log_refused(self):
        r.execute(1,args(stage="preflight"));log=self.run_dir(1)/"setup.log"
        outside=self.root/"outside";outside.write_text("protected");log.symlink_to(outside)
        with self.assertRaises(r.Blocked):r.execute(1,args())
        self.assertEqual(outside.read_text(),"protected")
    def test_exclusive_lock(self):
        with r.lock():
            with self.assertRaises(r.Blocked):
                with r.lock():pass
    def test_source_guard_excludes_secrets(self):
        with patch.dict(r.os.environ,{"AWS_ACCESS_KEY_ID":"fake","DATABRICKS_TOKEN":"fake","GOOGLE_CLIENT_SECRET":"fake","APP_PROFILE":"aws-secure"}):
            env=r.safe_env();self.assertNotIn("AWS_ACCESS_KEY_ID",env);self.assertNotIn("DATABRICKS_TOKEN",env);self.assertEqual(env["APP_PROFILE"],"local-demo")
if __name__=="__main__":unittest.main()
