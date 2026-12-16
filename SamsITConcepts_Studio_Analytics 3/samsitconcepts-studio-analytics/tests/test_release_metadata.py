import copy,sys,tempfile,unittest,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from release_metadata import generate
from release_contract import validate,valid_semver

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.repo=Path(self.tmp.name)
        self.git("init","-b","main"); self.git("config","user.name","Training"); self.git("config","user.email","training@example.invalid")
        (self.repo/"VERSION").write_text("1.2.3\n");self.git("add","VERSION");self.git("commit","-m","SIA-7: version")
        self.git("tag","-a","v1.2.3","-m","Training version")
    def git(self,*args): return subprocess.check_output(["git","-C",str(self.repo),*args],text=True,stderr=subprocess.STDOUT).strip()
    def release(self,tag="v1.2.3",mode="simulation",images=None):
        return generate(self.repo,tag,"SIA-7",12,101,"training/studio-analytics",mode,images)
    def test_good_release(self):
        r=self.release();self.assertEqual(r["source_commit"],self.git("rev-parse","HEAD"));self.assertEqual(r["artifact_mode"],"simulation")
        self.assertNotEqual(r["images"]["frontend"]["digest"],r["images"]["backend"]["digest"])
    def test_semver(self):
        for v in ("v1.2.3","v0.0.0","v1.0.0-rc.1"):self.assertTrue(valid_semver(v))
        for v in ("latest","v01.2.3","v1.2","v1.2.3-01","v1.2.3+build"):self.assertFalse(valid_semver(v))
    def test_dirty(self):
        (self.repo/"new").write_text("dirty")
        with self.assertRaisesRegex(ValueError,"clean"):self.release()
    def test_lightweight(self):
        self.git("tag","v1.2.4")
        with self.assertRaisesRegex(ValueError,"annotated"):self.release("v1.2.4")
    def test_version_mismatch(self):
        self.git("tag","-a","v1.2.4","-m","wrong")
        with self.assertRaisesRegex(ValueError,"VERSION"):self.release("v1.2.4")
    def test_tag_not_head(self):
        (self.repo/"other").write_text("new");self.git("add","other");self.git("commit","-m","SIA-7: another")
        with self.assertRaisesRegex(ValueError,"HEAD"):self.release()
    def test_tag_not_main(self):
        self.git("switch","-c","feature/SIA-7-test");(self.repo/"VERSION").write_text("1.2.4")
        self.git("add","VERSION");self.git("commit","-m","SIA-7: only feature");self.git("tag","-a","v1.2.4","-m","not main")
        with self.assertRaisesRegex(ValueError,"already be on main"):self.release("v1.2.4")
    def test_tamper_sim_digest(self):
        r=self.release();r["images"]["frontend"]["digest"]="sha256:"+"a"*64
        with self.assertRaisesRegex(ValueError,"simulated digest"):validate(r)
    def test_mutable_tag(self):
        r=self.release();r["images"]["frontend"]["repository"]+=":latest"
        with self.assertRaisesRegex(ValueError,"without a tag"):validate(r)
    def test_registry_reference(self):
        images={"frontend":{"repository":"123456789012.dkr.ecr.us-east-1.amazonaws.com/test-ui","digest":"sha256:"+"a"*64},"backend":{"repository":"123456789012.dkr.ecr.us-east-1.amazonaws.com/test-api","digest":"sha256:"+"b"*64}}
        r=self.release(mode="registry-reference",images=images)
        self.assertEqual(r["artifact_mode"],"registry-reference")
        # This proves syntax only, not presence in ECR.
    def test_registry_placeholder_denied(self):
        r=self.release();r["artifact_mode"]="registry-reference"
        with self.assertRaisesRegex(ValueError,"Placeholder ECR"):validate(r)
    def test_extra_field_denied(self):
        r=self.release();r["password"]="fake-example"
        with self.assertRaisesRegex(ValueError,"unexpected or missing"):validate(r)
if __name__=="__main__": unittest.main()
