import sys,tempfile,unittest,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate_pr import validate,BRANCH

def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],text=True,stderr=subprocess.STDOUT).strip()

class SourcePolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.repo=Path(self.tmp.name)
        git(self.repo,"init","-b","main"); git(self.repo,"config","user.name","Training");git(self.repo,"config","user.email","training@example.invalid")
        self.base=self.commit("SIA-5: bootstrap")
        git(self.repo,"switch","-c","feature/SIA-6-sample")
    def commit(self,message):
        f=self.repo/"sample.txt";f.write_text(f.read_text()+"\nnew" if f.exists() else "new")
        git(self.repo,"add","sample.txt");git(self.repo,"commit","-m",message)
        return git(self.repo,"rev-parse","HEAD")
    def check(self,head,branch="feature/SIA-6-sample",dest="main",base=None):
        return validate(self.repo,branch,dest,head,base or self.base)
    def test_good_feature(self):
        self.assertEqual(self.check(self.commit("SIA-6: add test"))["validated_commits"],1)
    def test_good_hotfix(self):
        h=self.commit("SIA-6: fix test")
        self.assertEqual(self.check(h,"hotfix/SIA-6-restore")["result"],"PASS")
    def test_bugfix(self):
        self.assertEqual(self.check(self.commit("SIA-6: fix"),"bugfix/SIA-6-handle-error")["result"],"PASS")
    def test_bad_branch(self):
        with self.assertRaisesRegex(ValueError,"Use feature"): self.check(self.commit("SIA-6: ok"),"fix/foo")
    def test_wrong_destination(self):
        with self.assertRaisesRegex(ValueError,"target main"): self.check(self.commit("SIA-6: ok"),dest="prod")
    def test_wrong_issue(self):
        with self.assertRaisesRegex(ValueError,"must start"): self.check(self.commit("SIA-9: wrong"))
    def test_all_commits_checked(self):
        self.commit("missing issue")
        with self.assertRaisesRegex(ValueError,"must start"): self.check(self.commit("SIA-6: valid"))
    def test_stale_base(self):
        h=self.commit("SIA-6: ok")
        git(self.repo,"switch","main");base=self.commit("SIA-8: another change")
        with self.assertRaisesRegex(ValueError,"has not incorporated"): self.check(h,base=base)
    def test_no_new_commits(self):
        with self.assertRaisesRegex(ValueError,"No new"): self.check(self.base)
    def test_bad_sha(self):
        with self.assertRaisesRegex(ValueError,"full 40"): self.check("HEAD")
    def test_merge_commits_disallowed(self):
        self.commit("SIA-6: one")
        git(self.repo,"switch","-c","extra",self.base)
        (self.repo/"extra.txt").write_text("other")
        git(self.repo,"add","extra.txt");git(self.repo,"commit","-m","SIA-6: extra")
        git(self.repo,"switch","feature/SIA-6-sample");git(self.repo,"merge","--no-ff","extra","-m","SIA-6: merge")
        with self.assertRaisesRegex(ValueError,"Merge commits"): self.check(git(self.repo,"rev-parse","HEAD"))
if __name__=="__main__": unittest.main()
