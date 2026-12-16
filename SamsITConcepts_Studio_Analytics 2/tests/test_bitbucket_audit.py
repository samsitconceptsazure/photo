import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_bitbucket import summarize,safe_url
from bootstrap_repositories import REPOS
def rule(k,**kwargs):return dict(kind=k,branch_match_kind="glob",pattern="main",**kwargs)
class AuditTest(unittest.TestCase):
    def test_snapshot(self):
        r=summarize(REPOS[0],{"is_private":True,"mainbranch":{"name":"main"}},[rule("push",users=[],groups=[]),rule("restrict_merges",users=[{"type":"user"}],groups=[]),rule("require_approvals_to_merge",value=1)])
        self.assertTrue(r["checks"]["direct_push_deny_all"])
        self.assertTrue(r["checks"]["minimum_approvals_configured"])
        self.assertFalse(r["checks"]["enforce_merge_checks_rule_present"])
    def test_gitops_two_approvals(self):
        r=summarize(REPOS[1],{"is_private":True},[rule("require_approvals_to_merge",value=1)])
        self.assertFalse(r["checks"]["minimum_approvals_configured"])
    def test_glob_manual(self):
        r=summarize(REPOS[0],{},[dict(kind="push",branch_match_kind="glob",pattern="*")])
        self.assertEqual(r["other_rules_requiring_review"],1)
        self.assertFalse(r["checks"]["direct_push_deny_all"])
    def test_prevent_auth_redirect(self):
        path="/2.0/repositories/w/r/branch-restrictions"
        self.assertTrue(safe_url("https://api.bitbucket.org"+path+"?page=2",path))
        for url in ("https://malicious.example"+path,"http://api.bitbucket.org"+path,"https://api.bitbucket.org@malicious.example"+path,"https://api.bitbucket.org/other"):
            self.assertFalse(safe_url(url,path))
if __name__=="__main__":unittest.main()
