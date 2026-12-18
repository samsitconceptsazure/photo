import hashlib,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from ci_release import host_e2e_gate

class E2EGate(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup)
        self.root=Path(self.t.name)
        self.d=self.root/"ci-evidence/e2e";self.d.mkdir(parents=True)
        self.env={"BITBUCKET_COMMIT":"a"*40,"BITBUCKET_BUILD_NUMBER":"12"}
        (self.d/"host-smoke.txt").write_text("synthetic test")
        self.r={"schema_version":1,"scope":"loopback-host","status":"PASS","commit":self.env["BITBUCKET_COMMIT"],"build":"12",
                "log_sha256":hashlib.sha256((self.d/"host-smoke.txt").read_bytes()).hexdigest()}
    def go(self):
        (self.d/"host-e2e.json").write_text(json.dumps(self.r))
        host_e2e_gate(self.root,self.env)
    def test_valid(self): self.go()
    def test_wrong_commit(self):
        self.r["commit"]="b"*40
        with self.assertRaises(ValueError):self.go()
    def test_wrong_build(self):
        self.r["build"]="11"
        with self.assertRaises(ValueError): self.go()
    def test_failed(self):
        self.r["status"]="FAIL"
        with self.assertRaises(ValueError): self.go()
    def test_tamper(self):
        (self.d/"host-smoke.txt").write_text("tampered")
        with self.assertRaises(ValueError): self.go()
    def test_missing(self):
        with self.assertRaises(ValueError):host_e2e_gate(self.root,self.env)
