import base64,datetime as dt,json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import security_gate as gate
from ci_release import claims_check,clean_env
from release_contract import validate

def report(severity="LOW",secrets=False):
    return {"SchemaVersion":2,"Results":[{"Vulnerabilities":[{"VulnerabilityID":"CVE-2025-1234","PkgName":"sample","InstalledVersion":"1.0","Severity":severity}],
        "Secrets":[{"Match":"synthetic-only"}] if secrets else []}]}
repo="{11111111-1111-1111-1111-111111111111}"
env="{22222222-2222-2222-2222-222222222222}"
step="{33333333-3333-3333-3333-333333333333}"
issuer="https://api.bitbucket.org/2.0/workspaces/example/pipelines-config/identity/oidc"
aud="ari:cloud:bitbucket::workspace/44444444-4444-4444-4444-444444444444"
def token(**kw):
    d={"iss":issuer,"aud":aud,"sub":f"{repo}:{env}:{step}","iat":1000,"exp":2000,**kw}
    return "unsigned."+base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")+".fixture"
def exception(**kw):
    return {"component":"backend","id":"CVE-2025-1234","package":"sample","version":"1.0","issue":"SIA-12","approver":"security reviewer","expires":"2026-01-10","reason":"Risk reviewed; upgrade scheduled",**kw}

class TestSecurity(unittest.TestCase):
    def test_low(self):self.assertEqual(gate.evaluate(report(),"backend",{})["status"],"PASS")
    def test_block_high(self):self.assertEqual(gate.evaluate(report("HIGH"),"backend",{})["status"],"BLOCK")
    def test_block_critical(self):self.assertEqual(gate.evaluate(report("CRITICAL"),"backend",{})["status"],"BLOCK")
    def test_block_unknown(self):self.assertEqual(gate.evaluate(report("UNKNOWN"),"backend",{})["status"],"BLOCK")
    def test_secret_no_leak(self):
        summary=gate.evaluate(report(secrets=True),"backend",{})
        self.assertEqual(summary["status"],"BLOCK");self.assertNotIn("synthetic-only",json.dumps(summary))
    def test_missing_report(self):
        with self.assertRaises(ValueError):gate.evaluate({},"backend",{})
    def test_malformed_severity(self):
        with self.assertRaises(ValueError):gate.evaluate(report("bad"),"backend",{})
    def test_malformed_findings(self):
        with self.assertRaises(ValueError):gate.evaluate({"SchemaVersion":2,"Results":[{"Secrets":"bad"}]},"backend",{})
    def exceptions(self,rows):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"exceptions.json";p.write_text(json.dumps(rows))
            return gate.load_exceptions(p,dt.date(2026,1,1))
    def test_exact_exception(self):
        ex=self.exceptions([exception()])
        self.assertEqual(gate.evaluate(report("HIGH"),"backend",ex)["exception_issues"],["SIA-12"])
        self.assertEqual(gate.evaluate(report("HIGH"),"frontend",ex)["status"],"BLOCK")
        self.assertEqual(gate.evaluate(report("CRITICAL"),"backend",ex)["status"],"BLOCK")
    def test_expired(self):
        with self.assertRaises(ValueError):self.exceptions([exception(expires="2025-12-31")])
    def test_long(self):
        with self.assertRaises(ValueError):self.exceptions([exception(expires="2026-03-01")])
    def test_wildcard(self):
        with self.assertRaises(ValueError):self.exceptions([exception(package="*")])
    def test_duplicate(self):
        with self.assertRaises(ValueError):self.exceptions([exception(),exception()])
    def test_unavailable_tool(self):
        with self.assertRaises(ValueError):gate.command(["definitely-not-an-installed-sia-tool"])
    def test_nonzero_tool(self):
        with self.assertRaises(ValueError):gate.command([sys.executable,"-c","raise SystemExit(9)"])
    def test_trivy_bad_report(self):
        with tempfile.TemporaryDirectory() as td:
            with patch.object(gate,"command",return_value=""):
                with self.assertRaises(OSError):gate.trivy(["fs","."],"source",{},Path(td)/"result",Path(td))
    def test_sign_key_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            with patch.object(gate,"command",return_value="fictional-public-key"):
                with self.assertRaises(ValueError):gate.sign_release(Path(td),{},"arn:aws:kms:us-east-1:123456789012:key/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa","0"*64,{})

class TestOIDC(unittest.TestCase):
    def check(self,t):return claims_check(t,issuer,aud,repo,env,now=1500)
    def test_expected_claims(self):self.assertTrue(self.check(token()))
    def test_wrong_issuer(self):
        with self.assertRaises(ValueError):self.check(token(iss="https://example.invalid"))
    def test_wrong_audience(self):
        with self.assertRaises(ValueError):self.check(token(aud="other"))
    def test_other_repo(self):
        with self.assertRaises(ValueError):self.check(token(sub=f"{step}:{env}:{step}"))
    def test_other_env(self):
        with self.assertRaises(ValueError):self.check(token(sub=f"{repo}:{step}:{step}"))
    def test_missing_env(self):
        with self.assertRaises(ValueError):self.check(token(sub=f"{repo}:{step}"))
    def test_expiry(self):
        with self.assertRaises(ValueError):self.check(token(exp=1499))
    def test_future_iat(self):
        with self.assertRaises(ValueError):self.check(token(iat=1700))
    def test_nbf(self):
        with self.assertRaises(ValueError):self.check(token(nbf=1700))
    def test_bad_jwt(self):
        with self.assertRaises(ValueError):self.check("not-jwt")
    def test_static_credentials_removed(self):
        clean=clean_env({"AWS_ACCESS_KEY_ID":"fake","AWS_SECRET_ACCESS_KEY":"fake","AWS_ENDPOINT_URL":"http://example.invalid","AWS_SESSION_TOKEN":"fake","BITBUCKET_STEP_OIDC_TOKEN":"fake","PATH":"/bin"},Path("/tmp/fixture"))
        self.assertFalse(any(k in clean for k in ("AWS_ACCESS_KEY_ID","AWS_SECRET_ACCESS_KEY","AWS_ENDPOINT_URL","AWS_SESSION_TOKEN","BITBUCKET_STEP_OIDC_TOKEN")))
        self.assertEqual(clean["AWS_PROFILE"],"sia-ci")

class TestEnvelopeAndProposal(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.out=Path(self.temp.name)/"evidence";self.out.mkdir()
        self.record={"schema_version":1,"version":"v0.1.1","source_commit":"a"*40,"issue":"SIA-12",
            "pull_request":1,"build_number":2,"source_repository":"fixture/studio-analytics",
            "created_at":"2026-12-17T01:00:00Z","artifact_mode":"registry-reference",
            "images":{c:{"repository":f"111111111111.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-fixture-{c}",
                         "digest":"sha256:"+d*64} for c,d in (("frontend","1"),("backend","2"))}}
        files=["plan.json","preflight.json","tool-versions.json","source-gates.json","trivy-source.json","container-smoke.json","signing-public.pem"]
        for c in ("frontend","backend"):
            files += [f"{p}-{c}.{ext}" for p,ext in [("trivy","json"),("sbom","cdx.json"),("build-evidence","json"),("published","json"),("scan","json"),("signature","json")]]
        for f in files:(self.out/f).write_text("fictional signed evidence fixture")
        self.hash=gate.sha(self.out/"signing-public.pem")
        (self.out/"release.json").write_text(json.dumps(self.record))
        (self.out/"security-envelope.sig").write_text("mocked signature")
        gate.save(self.out/"security-envelope.json",{"schema_version":1,"status":"PASS","release":self.record,"files":{f:gate.sha(self.out/f) for f in files}})
    def test_valid_fixture(self):
        # Crypto verification mocked; separately actual Cosign sign/verify tested.
        with patch.object(gate,"command",return_value=""):
            self.assertEqual(gate.verify_envelope(self.out,self.hash),self.record)
    def test_tamper_sbom(self):
        (self.out/"sbom-frontend.cdx.json").write_text("changed")
        with patch.object(gate,"command",return_value=""):
            with self.assertRaises(ValueError):gate.verify_envelope(self.out,self.hash)
    def test_tamper_release(self):
        self.record["images"]["frontend"]["digest"]="sha256:"+"3"*64
        (self.out/"release.json").write_text(json.dumps(self.record))
        with patch.object(gate,"command",return_value=""):
            with self.assertRaises(ValueError):gate.verify_envelope(self.out,self.hash)
    def test_wrong_key(self):
        with self.assertRaises(ValueError):gate.verify_envelope(self.out,"0"*64)
    def test_signature_failure(self):
        with patch.object(gate,"command",side_effect=ValueError("invalid signature")):
            with self.assertRaises(ValueError):gate.verify_envelope(self.out,self.hash)
    def test_local_dev_proposal(self):
        import shutil
        from propose_gitops import proposal
        root=Path(__file__).resolve().parents[2]; repo=Path(self.temp.name)/"gitops"
        source=root/"samsitconcepts-studio-analytics-gitops"
        if not source.exists():self.skipTest("Cumulative sibling GitOps repo required for local integration only")
        shutil.copytree(source,repo,ignore=shutil.ignore_patterns("__pycache__",".git"))
        gate.command(["git","init","-b","main"],repo)
        gate.command(["git","add","."],repo)
        gate.command(["git","-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-m","SIA-12: init"],repo)
        branch=proposal(repo,self.out/"release.json",self.record,"EVIDENCE:fictional-fixture",os.environ.copy())
        self.assertEqual(branch,"promotion/SIA-12-release-2")
        result=json.loads((repo/"overlays/dev/release-lock.json").read_text())
        self.assertEqual(result["release"],self.record)
        for env in ("qa","prod"):self.assertIsNone(json.loads((repo/f"overlays/{env}/release-lock.json").read_text())["release"])
