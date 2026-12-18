import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from plan_guard import inspect
class PlanTests(unittest.TestCase):
    def sample(self,action):
        return {"format_version":"1.2","complete":True,"errored":False,"resource_changes":[{"address":"aws_sns_topic.alerts","mode":"managed","provider_name":"registry.terraform.io/hashicorp/aws","change":{"actions":action,"after":{"name":"studio-analytics-demo-observability"}}}]}
    def test_create(self):self.assertEqual(inspect(self.sample(["create"]),"studio-analytics-demo")[0]["action"],"create")
    def test_destroy(self):
        for action in (["delete"],["delete","create"],["read"]):
            with self.assertRaises(ValueError):inspect(self.sample(action),"studio-analytics-demo")
    def test_drift(self):
        p=self.sample(["update"]);p["resource_drift"]=[{}]
        with self.assertRaises(ValueError):inspect(p,"studio-analytics-demo")
    def test_scope(self):
        p=self.sample(["create"]);p["resource_changes"][0]["address"]="aws_eks_cluster.prod"
        with self.assertRaises(ValueError):inspect(p,"studio-analytics-demo")
