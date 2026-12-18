#!/usr/bin/env python3
"""Render a staged Kustomize overlay from the existing immutable release lock.
No apply, registry push, Git write, or network calls (other than optional local
M04 Cosign blob verification; no registry authentication is performed here).
"""
import argparse,hashlib,json,os,re,shutil,subprocess,sys,tempfile
from pathlib import Path
from gitops_release import read_lock,check_lock,require
from release_contract import COMPONENTS,PLACEHOLDER,simulated_digest

ROOT=Path(__file__).resolve().parents[1]
ENVS=("dev","qa","prod")

def fixture():
    commit="a"*40; build=501
    return {"schema_version":1,"version":"v0.5.0","source_commit":commit,"issue":"SIA-16",
            "pull_request":501,"build_number":build,"source_repository":"training/samsitconcepts-studio-analytics",
            "created_at":"2026-12-17T00:00:00Z","artifact_mode":"simulation",
            "images":{c:{"repository":f"{PLACEHOLDER}/studio-analytics-{c}","digest":simulated_digest(commit,build,c)} for c in COMPONENTS}}

def expected_ref(record,component):
    item=record["images"][component]
    return item["repository"]+"@"+item["digest"]

def check_registry_scope(record,account,prefix):
    require(record["artifact_mode"]=="registry-reference","Sandbox render requires real registry references, not simulation")
    require(re.fullmatch(r"[0-9]{12}",account or "") is not None and account!="000000000000","Explicit approved sandbox account required")
    require(re.fullmatch(r"studio-analytics-[a-z0-9][a-z0-9-]{1,30}",prefix or "") is not None,"Explicit approved LAB11 repository prefix required")
    for c in COMPONENTS:
        require(record["images"][c]["repository"]==f"{account}.dkr.ecr.us-east-1.amazonaws.com/{prefix}-{c}","Unexpected ECR repository or account/region")
    return True

def read_record(repo,environment,mode):
    lock=read_lock(repo,environment)
    if lock["release"] is None:
        require(mode=="preview","Release lock is uninitialized. Open an approved promotion first")
        return fixture(),"fixture-uninitialized"
    if mode=="sandbox":
        require(environment=="dev","Sandbox executable candidate is DEV only; QA/PROD are review-only")
        require(lock["release"]["artifact_mode"]=="registry-reference","Simulation release cannot enter sandbox")
    return lock["release"],"committed-lock"

def verify_m04(repo,env,record,app_repo,evidence,public_hash):
    require(app_repo and evidence and public_hash,"Sandbox rendering requires application repo, original signed M04 evidence, and independently approved public-key SHA256")
    verifier=app_repo/"scripts/security_gate.py"
    require(verifier.is_file(),"M04 trusted application verifier missing")
    require(re.fullmatch(r"[0-9a-f]{64}",public_hash) is not None,"Expected approved public key SHA256")
    signed=json.loads((evidence/"release.json").read_text())
    require(signed==record,"Signed release record differs from committed DEV lock")
    # Run only from an independently trusted application repository revision.
    result=subprocess.run([sys.executable,str(verifier),"verify","--out",str(evidence),"--public-key-sha256",public_hash],capture_output=True,text=True,timeout=90)
    require(result.returncode==0,"M04 envelope signature or evidence verification failed")
    lock=read_lock(repo,env)
    if lock["change"]["action"]=="promote":
        expected=f"EVIDENCE:build-{record['build_number']}-{hashlib.sha256((evidence/'security-envelope.json').read_bytes()).hexdigest()[:12]}"
        require(lock["change"]["evidence_ref"]==expected,"DEV promotion does not reference the verified M04 envelope")
    return True

def build(repo,environment,record,mode,origin,kustomize="kustomize"):
    require(environment in ENVS and mode in ("preview","sandbox"),"Invalid environment or mode")
    for d in ("base","overlays"):
        source=repo/d
        require(source.is_dir() and not source.is_symlink(),"Expected local source directory")
        require(not any(p.is_symlink() for p in source.rglob("*")),"Symlink in manifest source prohibited")
    with tempfile.TemporaryDirectory(prefix="studio-kustomize-") as temp:
        stage=Path(temp)
        for d in ("base","overlays"):shutil.copytree(repo/d,stage/d)
        generated=stage/"overlays"/environment/"generated-release"
        require(not generated.exists(),"Generated-release is never committed; derive it from lock")
        generated.mkdir()
        annotations={"studio-analytics/release-version":record["version"],"studio-analytics/source-commit":record["source_commit"],
                     "studio-analytics/build-number":str(record["build_number"]),"studio-analytics/artifact-mode":record["artifact_mode"],
                     "studio-analytics/render-mode":mode,"studio-analytics/release-origin":origin}
        component={"apiVersion":"kustomize.config.k8s.io/v1alpha1","kind":"Component",
                   "images":[{"name":f"studio-analytics-{c}","newName":record["images"][c]["repository"],"digest":record["images"][c]["digest"]} for c in COMPONENTS],
                   "commonAnnotations":annotations}
        (generated/"kustomization.yaml").write_text(json.dumps(component,indent=2)+"\n")
        try:
            result=subprocess.run([kustomize,"build",str(stage/"overlays"/environment)],capture_output=True,text=True,timeout=90)
        except FileNotFoundError as e:raise ValueError("Approved Kustomize binary required") from e
        require(result.returncode==0,"Kustomize render failed: "+result.stderr.strip()[:500])
        for c in COMPONENTS:require(expected_ref(record,c) in result.stdout,f"Kustomize did not inject {c} digest")
        require(":unrendered" not in result.stdout,"Unrendered placeholder remains")
        return result.stdout

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=ROOT);p.add_argument("--env",choices=ENVS,required=True)
    p.add_argument("--mode",choices=("preview","sandbox"),default="preview")
    p.add_argument("--account");p.add_argument("--prefix");p.add_argument("--app-repo",type=Path);p.add_argument("--evidence-dir",type=Path)
    p.add_argument("--public-key-sha256");p.add_argument("--kustomize",default="kustomize");p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(argv);repo=a.repo.resolve()
    try:
        require(not a.out.exists(),"Refuse to overwrite existing output; use a fresh path")
        require(a.mode!="sandbox" or a.env=="dev","Sandbox render is DEV only")
        record,origin=read_record(repo,a.env,a.mode)
        if a.mode=="sandbox":
            check_registry_scope(record,a.account,a.prefix)
            verify_m04(repo,a.env,record,a.app_repo.resolve() if a.app_repo else None,a.evidence_dir.resolve() if a.evidence_dir else None,a.public_key_sha256)
        rendered=build(repo,a.env,record,a.mode,origin,a.kustomize)
        # Validation is mandatory for the executable renderer and CI preview.
        from validate_render import validate_manifest
        validate_manifest(rendered,a.env,record,a.mode)
        a.out.parent.mkdir(parents=True,exist_ok=True)
        with a.out.open("x") as f:f.write(rendered)
        print(f"{a.env}: {a.mode} ({origin}), {record['version']}, sha256={hashlib.sha256(rendered.encode()).hexdigest()}; generated only, NOT applied",file=sys.stderr)
    except (ValueError,OSError,KeyError,TypeError,subprocess.TimeoutExpired,ImportError) as e:p.exit(2,f"BLOCKED: {e}\n")
if __name__=="__main__":main()
