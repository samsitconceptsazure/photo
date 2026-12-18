#!/usr/bin/env python3
"""Prepare an isolated build context from independently reviewed sources/tools."""
import argparse,hashlib,re,shutil
from pathlib import Path
from release_contract import require
G=Path(__file__).resolve().parents[1]
def prepare(out,app,kustomize,cosign,khash,chash):
    for path,digest in ((kustomize,khash),(cosign,chash)):
        require(path.is_file() and re.fullmatch("[a-f0-9]{64}",digest or "") and hashlib.sha256(path.read_bytes()).hexdigest()==digest,"Tool SHA256 mismatch")
    require((app/"backend/app/integration_contract.py").read_bytes()==(G/"scripts/integration_contract.py").read_bytes(),"M08 contract differs between reviewed repos")
    out.mkdir(parents=True,exist_ok=False)
    for sub in ("base","overlays","runtime_security"):
        require(not any(p.is_symlink() for p in (G/sub).rglob("*")),"Source symlink")
        shutil.copytree(G/sub,out/"gitops"/sub)
    (out/"gitops/scripts").mkdir(parents=True);(out/"app/scripts").mkdir(parents=True)
    for f in ("observability.py","release_assurance.py","integration_contract.py","security_profile.py","argocd_generate.py","gitops_release.py","release_contract.py","validate_pr.py","render_overlay.py","validate_render.py"):
        shutil.copyfile(G/"scripts"/f,out/"gitops/scripts"/f)
    for f in ("security_gate.py","release_contract.py"):
        shutil.copyfile(app/"scripts"/f,out/"app/scripts"/f)
    for f in ("Dockerfile","plugin.yaml"):shutil.copyfile(G/"argocd/cmp"/f,out/f)
    shutil.copyfile(G/"requirements-render.lock",out/"requirements-render.lock")
    (out/"tools").mkdir();shutil.copyfile(kustomize,out/"tools/kustomize");shutil.copyfile(cosign,out/"tools/cosign")
    (out/"tools/SHA256SUMS").write_text(f"{khash}  kustomize\n{chash}  cosign\n")
    # Lock records are intentionally not baked: Git lock is the only changing input.
    for lock in (out/"gitops/overlays").glob("*/release-lock.json"):lock.unlink()
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for x in ("out","app-repo","kustomize","cosign"):p.add_argument("--"+x,type=Path,required=True)
    for x in ("kustomize-sha256","cosign-sha256"):p.add_argument("--"+x,required=True)
    a=p.parse_args()
    try:prepare(a.out,a.app_repo,a.kustomize,a.cosign,a.kustomize_sha256,a.cosign_sha256)
    except (ValueError,OSError) as e:p.exit(2,f"BLOCKED: {e}\n")
    print("Trusted build context prepared; Docker not invoked.")
