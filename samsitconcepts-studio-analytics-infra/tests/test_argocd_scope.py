import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from verify_argocd_scope import check_namespaces
class TestScope(unittest.TestCase):
    def test_empty_namespace_list(self):self.assertEqual(set(check_namespaces([],["dev"])),{"argocd","ui-dev","api-dev"})
    def test_existing_owned(self):
        x={"metadata":{"name":"argocd","labels":{"studio-analytics/platform":"dedicated-argocd"}}}
        self.assertIn("argocd",check_namespaces([x],["dev"]))
    def test_shared_argocd(self):
        with self.assertRaises(ValueError):check_namespaces([{"metadata":{"name":"argocd"}}],["dev"])
    def test_prod_unowned(self):
        with self.assertRaises(ValueError):check_namespaces([{"metadata":{"name":"ui"}}],["dev","qa","prod"])
    def test_skip_qa(self):
        with self.assertRaises(ValueError):check_namespaces([],["dev","prod"])
