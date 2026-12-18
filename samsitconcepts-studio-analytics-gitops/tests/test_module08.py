import copy
import json
import sys
import unittest
from pathlib import Path

import yaml

G=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(G/"scripts"))
from test_module07 import P
from test_module06 import rec
from argocd_generate import build, sequence
from security_profile import transform, validate_profile
from m08_prerequisites import resources

C={**copy.deepcopy(P),"module08":{"approval_ref":"LAB-29","migration_role_arn":"arn:aws:iam::111111111111:role/studio-analytics-fixture-m08-migrate",
    "s3_bucket":"studio-analytics-fictional","bedrock_model_id":"fixture.model","databricks":None}}

class Module08(unittest.TestCase):
    def test_migration_prerequisites(self):
        sa,policy=resources(C)
        self.assertFalse(sa["automountServiceAccountToken"])
        self.assertEqual(sa["metadata"]["namespace"],"api-dev")
        self.assertIn("169.254.170.23/32",str(policy))
        self.assertNotIn("0.0.0.0/0",str(policy))
    def test_migration_hook(self):
        r=rec()
        docs=list(yaml.safe_load_all(transform(sequence(build(G,"dev",r,"sandbox","committed-lock"),"dev",r),"dev",validate_profile(C,"dev",C["account"]))))
        jobs=[x for x in docs if x["kind"]=="Job"]
        pre=next(x for x in jobs if x["metadata"]["annotations"]["argocd.argoproj.io/hook"]=="PreSync")
        spec=pre["spec"]["template"]["spec"]
        self.assertEqual(spec["serviceAccountName"],"studio-analytics-migrate")
        self.assertFalse(spec["automountServiceAccountToken"])
        self.assertEqual(spec["containers"][0]["command"],["python","-m","app.migrate"])
        self.assertIn("@sha256:",spec["containers"][0]["image"])
        self.assertNotIn("Secret",str(spec["volumes"]))
        cm=next(x for x in docs if x["kind"]=="ConfigMap" and x["metadata"]["namespace"]=="api-dev")
        self.assertEqual(json.loads(cm["data"]["M08_INTEGRATIONS"]),C["module08"])
        self.assertFalse(any(x["kind"] in ("Ingress","Secret") for x in docs))
    def test_wrong_role_no_ticket_and_prod(self):
        for key,value in (("migration_role_arn",P["role_arn"]),("approval_ref","bad"),("s3_bucket","external")):
            with self.assertRaises(ValueError):
                validate_profile({**C,"module08":{**C["module08"],key:value}},"dev",C["account"])
        with self.assertRaises(ValueError):validate_profile(C,"prod",C["account"])
    def test_mirror_contract(self):
        app=G.parent/"samsitconcepts-studio-analytics/backend/app/integration_contract.py"
        if not app.is_file():self.skipTest("Independent GitOps clone; CMP build enforces mirrored contract")
        self.assertEqual(app.read_bytes(),(G/"scripts/integration_contract.py").read_bytes())
