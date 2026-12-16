import sys,tempfile,unittest,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from bootstrap_repositories import REPOS,setup
class BootstrapTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        for n in REPOS:(self.root/n).mkdir()
    def test_dry_run(self):
        setup(self.root)
        self.assertTrue(all(not (self.root/n/".git").exists() for n in REPOS))
    def test_apply_repeat(self):
        setup(self.root,"sandbox-training",True);setup(self.root,"sandbox-training",True)
        for n in REPOS:
            repo=self.root/n; self.assertTrue((repo/".git").is_dir())
            origin=subprocess.check_output(["git","-C",str(repo),"remote","get-url","origin"],text=True).strip()
            self.assertEqual(origin,f"git@bitbucket.org:sandbox-training/{n}.git")
    def test_existing_origin_preserved(self):
        setup(self.root,"sandbox-training",True)
        with self.assertRaisesRegex(ValueError,"will not overwrite"):setup(self.root,"different-workspace",True)
    def test_bad_workspace(self):
        with self.assertRaisesRegex(ValueError,"workspace slug"):setup(self.root,"bad/workspace",True)
    def test_outer_repo_denied(self):
        subprocess.run(["git","init","-b","main",str(self.root)],check=True,stdout=subprocess.DEVNULL)
        with self.assertRaisesRegex(ValueError,"nested"):setup(self.root,None,True)
if __name__=="__main__":unittest.main()
