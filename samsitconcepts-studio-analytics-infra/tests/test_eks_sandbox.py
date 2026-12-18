import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from verify_eks_sandbox import scope,namespace_ok
class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.account="111111111111";self.name="studio-analytics-fixture";self.i={"Account":self.account}
        self.d={"arn":f"arn:aws:eks:us-east-1:{self.account}:cluster/{self.name}","status":"ACTIVE","tags":{"Project":"studio-analytics","Environment":"sandbox"},"endpoint":"https://fixture.example.invalid","certificateAuthority":{"data":"fictional-ca"},"resourcesVpcConfig":{"endpointPublicAccess":False}}
        self.c={"clusters":[{"cluster":{"server":self.d["endpoint"],"certificate-authority-data":"fictional-ca"}}],"contexts":[{}]}
    def check(self):return scope(self.account,self.name,self.i,self.d,self.c)
    def test_expected(self):self.assertTrue(self.check())
    def test_wrong_account(self):
        self.i["Account"]="222222222222"
        with self.assertRaises(ValueError):self.check()
    def test_wrong_server(self):
        self.c["clusters"][0]["cluster"]["server"]="https://other.example.invalid"
        with self.assertRaises(ValueError):self.check()
    def test_wrong_ca(self):
        self.c["clusters"][0]["cluster"]["certificate-authority-data"]="other"
        with self.assertRaises(ValueError):self.check()
    def test_prod_tag(self):
        self.d["tags"]["Environment"]="production"
        with self.assertRaises(ValueError):self.check()
    def test_public_api(self):
        self.d["resourcesVpcConfig"]={"endpointPublicAccess":True,"publicAccessCidrs":["0.0.0.0/0"]}
        with self.assertRaises(ValueError):self.check()
    def test_unknown_namespace(self):self.assertFalse(namespace_ok({"metadata":{"name":"api-dev"}},"api"))
    def test_owned_namespace(self):self.assertTrue(namespace_ok({"metadata":{"name":"api-dev","labels":{"studio-analytics/environment":"dev","studio-analytics/component":"api"}}},"api"))
