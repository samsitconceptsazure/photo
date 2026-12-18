#!/usr/bin/env python3
"""Local cryptographic wiring exercise: fictional registry refs + ephemeral key.
NO ECR image exists, no cloud trust, no deploy; all candidate bytes are destroyed.
"""
import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/"samsitconcepts-studio-analytics-gitops";A=ROOT/"samsitconcepts-studio-analytics"
sys.path.insert(0,str(G/"scripts"))
from render_overlay import fixture
def run(*args,expect=0,env=None):
 p=subprocess.run([str(x) for x in args],env=env,capture_output=True,text=True,timeout=90)
 if p.returncode!=expect:raise RuntimeError(f"Unexpected exit={p.returncode} for {Path(str(args[0])).name}: {p.stderr[:300]}")
 return p
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if not shutil.which("cosign") or not shutil.which("kustomize"):raise RuntimeError("Install approved Cosign and Kustomize")
 with tempfile.TemporaryDirectory(prefix="studio-signed-fixture-") as t:
  root=Path(t);e=root/"signed";e.mkdir();repo=root/"gitops";repo.mkdir()
  for d in ("base","overlays"):shutil.copytree(G/d,repo/d)
  r=fixture();r["artifact_mode"]="registry-reference"
  for c,d in [("frontend","1"),("backend","2")]:
   r["images"][c]={"repository":f"111111111111.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-fixture-{c}","digest":"sha256:"+d*64}
  (e/"release.json").write_text(json.dumps(r))
  files={"plan.json","preflight.json","tool-versions.json","source-gates.json","trivy-source.json","container-smoke.json","signing-public.pem"}
  for c in ("frontend","backend"):
   files.update(f"{p}-{c}.{ext}" for p,ext in [("trivy","json"),("sbom","cdx.json"),("build-evidence","json"),("published","json"),("scan","json"),("signature","json")])
  for name in files-{"signing-public.pem"}:(e/name).write_text(json.dumps({"classification":"FICTIONAL TEST DATA, NOT ACTUAL SCAN","file":name}))
  key=root/"ephemeral";env={**os.environ,"COSIGN_PASSWORD":"fixture-only-local-temporary"}
  run("cosign","generate-key-pair","--output-key-prefix",key,env=env)
  shutil.copy(root/"ephemeral.pub",e/"signing-public.pem")
  envelope={"schema_version":1,"status":"PASS","release":r,"files":{n:sha(e/n) for n in files}}
  (e/"security-envelope.json").write_text(json.dumps(envelope,sort_keys=True))
  run("cosign","sign-blob","--yes","--tlog-upload=false","--key",root/"ephemeral.key","--output-signature",e/"security-envelope.sig",e/"security-envelope.json",env=env)
  lock={"schema_version":1,"environment":"dev","release":r,"change":{"action":"promote","source":"app","previous_revision":None,"evidence_ref":f"EVIDENCE:build-{r['build_number']}-{sha(e/'security-envelope.json')[:12]}"}}
  (repo/"overlays/dev/release-lock.json").write_text(json.dumps(lock))
  args=(sys.executable,G/"scripts/render_overlay.py","--repo",repo,"--env","dev","--mode","sandbox","--account","111111111111","--prefix","studio-analytics-fixture","--app-repo",A,"--evidence-dir",e,"--public-key-sha256",sha(e/"signing-public.pem"))
  run(*args,"--out",root/"dev-candidate.yaml")
  print("PASS: real Cosign local signed envelope -> guarded Kustomize candidate; fictional registry references only")
  (e/"trivy-source.json").write_text("tampered fixture")
  run(*args,"--out",root/"blocked.yaml",expect=2)
  assert not (root/"blocked.yaml").exists()
  print("PASS: tampered signed evidence blocked, no output")
  print("Ephemeral signing key, fictional records and candidate deleted; no AWS assumed or registry claims")
if __name__=="__main__":main()
