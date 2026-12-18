import copy
import sys
import unittest
from pathlib import Path
import yaml
G=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(G/"scripts"))
from test_module06 import rec, POLICY
from argocd_generate import build, sequence
from security_profile import transform, validate_profile, load_profile

P={"schema_version":1,"mode":"aws-secure","account":"111111111111",
   "role_arn":"arn:aws:iam::111111111111:role/studio-analytics-fixture-m07-api",
   "secret_arn":"arn:aws:secretsmanager:us-east-1:111111111111:secret:studio-analytics/fixture/dev/authz-AbCd12",
   "parameter":"/studio-analytics/fixture/dev/runtime","db_host":"fixture.cluster-abcd.us-east-1.rds.amazonaws.com",
   "db_name":"studio","db_user":"studio_analytics_app","ca_sha256":"a"*64,
   "alb_arn":"arn:aws:elasticloadbalancing:us-east-1:111111111111:loadbalancer/app/fixture/1234567890abcdef",
   "oidc_client":"fixture.apps.googleusercontent.com","https_cidrs":["10.20.1.0/24"],
   "db_cidrs":["10.20.2.0/24"],"edge_cidrs":["10.20.3.0/24"]}

class SecurityProfileTests(unittest.TestCase):
    def test_disabled_default(self):
        for env in ("dev","qa","prod"):
            self.assertEqual(load_profile(G,env,POLICY["sandbox_account"])["mode"],"disabled")
    def test_valid_secure(self):
        self.assertEqual(validate_profile(P,"dev",P["account"]),P)
    def test_bad_values(self):
        for key,value in [("https_cidrs",["0.0.0.0/0"]),("https_cidrs",["169.254.169.254/32"]),
                          ("db_cidrs",["8.8.8.8/32"]),("edge_cidrs",[]),("account","222222222222"),
                          ("db_user","master"),("db_host","evil.example.org"),("ca_sha256","bad"),
                          ("secret_arn","*")]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                validate_profile({**P,key:value},"dev",P["account"])
    def test_no_secure_qa_prod(self):
        for e in ("qa","prod"):
            with self.assertRaises(ValueError):validate_profile(P,e,P["account"])
    def test_real_render(self):
        r=rec()
        raw=sequence(build(G,"dev",r,"sandbox","committed-lock"),"dev",r)
        self.assertEqual(transform(raw,"dev",{"mode":"disabled"}),raw)
        out=list(yaml.safe_load_all(transform(raw,"dev",validate_profile(copy.deepcopy(P),"dev",P["account"]))))
        self.assertEqual(len(out),23)
        self.assertFalse(any(x["kind"] in ("Secret","Ingress") for x in out))
        api=next(x for x in out if x["kind"]=="Deployment" and x["metadata"]["namespace"]=="api-dev")
        self.assertFalse(api["spec"]["template"]["spec"]["automountServiceAccountToken"])
        self.assertEqual(api["spec"]["template"]["spec"]["serviceAccountName"],"studio-analytics-api")
        self.assertIn("studio-rds-ca",str(api))
        self.assertTrue(all(x["spec"]["type"]=="ClusterIP" for x in out if x["kind"]=="Service"))
        policy=next(x for x in out if x["metadata"]["name"]=="m07-api-approved-egress")
        self.assertIn("169.254.170.23/32",str(policy))
        self.assertNotIn("169.254.169.254",str(policy))
        smoke=next(x for x in out if x["kind"]=="Job" and x["metadata"]["annotations"]["argocd.argoproj.io/hook"]=="PostSync")
        code=smoke["spec"]["template"]["spec"]["containers"][0]["command"][2]
        compile(code,"post","exec")
        self.assertIn("error.code==401",code)
