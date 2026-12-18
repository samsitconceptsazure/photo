#!/usr/bin/env python3
"""Fail-closed DevSecOps gates. Raw findings stay in temporary directories."""
import argparse, datetime as dt, hashlib, json, os, re, subprocess, tempfile, tarfile, shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
COMPONENTS={"source","frontend","backend"}

def require(ok, message):
    if not ok: raise ValueError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n",encoding="utf-8")

def command(args,cwd=None,env=None,ok=(0,)):
    try:
        r=subprocess.run(args,cwd=cwd,env=env,capture_output=True,text=True,timeout=1800)
    except (OSError,subprocess.TimeoutExpired) as exc:
        raise ValueError(f"{args[0]} unavailable or timed out") from exc
    require(r.returncode in ok,f"{args[0]} failed (exit {r.returncode}); sanitized diagnostics only")
    return r.stdout

def load_exceptions(path,today=None):
    today=today or dt.datetime.now(dt.timezone.utc).date()
    rows=json.loads(path.read_text())
    require(isinstance(rows,list),"Exception list must be an array")
    result={}
    for row in rows:
        require(isinstance(row,dict) and set(row)=={"component","id","package","version","issue","approver","expires","reason"},"Invalid exception fields")
        require(all(isinstance(x,str) and x.strip() and len(x)<=300 for x in row.values()),"Invalid exception value")
        require(row["component"] in COMPONENTS and re.fullmatch(r"(CVE-\d{4}-\d{4,}|GHSA-[a-z0-9-]+)",row["id"]),"Exception requires exact vulnerability ID")
        require(not any(ch in row[k] for k in ("package","version") for ch in "*?[]"),"Wildcards prohibited")
        require(re.fullmatch(r"[A-Z][A-Z0-9]{1,9}-[1-9][0-9]*",row["issue"]),"Approved issue reference required")
        expires=dt.date.fromisoformat(row["expires"])
        require(today<=expires<=today+dt.timedelta(days=30),"Expired or overlong exception (max 30 days)")
        key=tuple(row[k] for k in ("component","id","package","version"))
        require(key not in result,"Duplicate exception")
        result[key]=row
    return result

def evaluate(report,component,exceptions):
    require(component in COMPONENTS,"Unknown component")
    require(isinstance(report,dict) and report.get("SchemaVersion")==2 and isinstance(report.get("Results"),list),"Missing/malformed Trivy report")
    counts={}; exceptions_used=[]; blocked=0
    for result in report["Results"]:
        require(isinstance(result,dict),"Malformed result")
        for field in ("Vulnerabilities","Secrets"):
            items=result.get(field) or []
            require(isinstance(items,list),"Malformed finding list")
            if field=="Secrets":
                require(all(isinstance(x,dict) for x in items),"Malformed secret")
                counts["SECRET"]=counts.get("SECRET",0)+len(items); blocked+=len(items)
                continue
            for item in items:
                require(isinstance(item,dict),"Malformed vulnerability")
                key=(component,item.get("VulnerabilityID"),item.get("PkgName"),item.get("InstalledVersion"))
                require(all(isinstance(x,str) and x for x in key),"Missing vulnerability identity")
                severity=item.get("Severity")
                require(severity in {"UNKNOWN","LOW","MEDIUM","HIGH","CRITICAL"},"Invalid severity")
                counts[severity]=counts.get(severity,0)+1
                if severity=="HIGH" and key in exceptions:
                    exceptions_used.append(exceptions[key]["issue"])
                elif severity in {"HIGH","CRITICAL","UNKNOWN"}:
                    blocked+=1
    return {"component":component,"status":"PASS" if not blocked else "BLOCK","counts":counts,
            "blocking_findings":blocked,"exception_issues":sorted(set(exceptions_used))}

def trivy(args,component,exceptions,out,cwd):
    with tempfile.TemporaryDirectory(prefix="sia-trivy-") as temp:
        raw=Path(temp)/"report.json"
        # Do not filter severity at scanner level; all secrets and unknown severity are blocked.
        command(["trivy",*args,"--scanners","vuln,secret","--format","json","--output",str(raw),"--exit-code","0","--timeout","15m"],cwd)
        summary=evaluate(json.loads(raw.read_text()),component,exceptions)
        save(out,summary)
        require(summary["status"]=="PASS",f"{component}: vulnerability/secret gate blocked")
        return summary

def source_scan(repo,out):
    out.mkdir(parents=True,exist_ok=False)
    exceptions=load_exceptions(repo/"security/exceptions.json")
    # Git history including branch; caller must supply a full clone. Raw output never retained.
    require(command(["git","rev-parse","--is-shallow-repository"],repo).strip()=="false","Full Git history required")
    with tempfile.TemporaryDirectory(prefix="sia-source-") as temp:
        temp=Path(temp)
        command(["gitleaks","git","--redact=100","--report-format","json","--report-path",str(temp/"leaks.json"),"--exit-code","1",str(repo)],repo)
        snapshot=temp/"source"; snapshot.mkdir()
        archive=temp/"source.tar"
        command(["git","archive","--format=tar","-o",str(archive),"HEAD"],repo)
        with tarfile.open(archive) as tf:tf.extractall(snapshot,filter="data")
        require(sha(snapshot/"security/exceptions.json")==sha(repo/"security/exceptions.json"),"Uncommitted exception policy")
        command(["gitleaks","dir","--redact=100","--exit-code","1",str(snapshot)],snapshot)
        semgrep=json.loads(command(["semgrep","scan","--config",str(snapshot/"security/semgrep.yml"),"--error","--strict","--disable-nosem","--no-git-ignore","--metrics","off","--json",str(snapshot/"backend/app"),str(snapshot/"frontend/app"),str(snapshot/"frontend/lib")],snapshot))
        targets=semgrep.get("paths",{}).get("scanned",[])
        require(isinstance(targets,list) and any("backend/app/" in x for x in targets) and any("frontend/" in x for x in targets) and not semgrep.get("errors") and not semgrep.get("results"),"SAST coverage empty or incomplete")
        # Trivy recognizes conventional requirements.txt; preserve exact locked contents.
        shutil.copy2(snapshot/"backend/requirements.lock",snapshot/"backend/requirements.txt")
        trivy(["fs",str(snapshot)],"source",exceptions,out/"trivy-source.json",snapshot)
    save(out/"source-gates.json",{"status":"PASS","gitleaks":"PASS","semgrep":"PASS","trivy":"PASS",
        "commit":command(["git","rev-parse","HEAD"],repo).strip(),"exception_file_sha256":sha(repo/"security/exceptions.json")})

def archive_scan(repo,out,images):
    exceptions=load_exceptions(repo/"security/exceptions.json")
    for component,tag in images.items():
        with tempfile.TemporaryDirectory(prefix="sia-image-") as temp:
            archive=Path(temp)/"image.tar"
            command(["docker","save","-o",str(archive),tag])
            local_id=command(["docker","image","inspect","--format","{{.Id}}",tag]).strip()
            require(re.fullmatch(r"sha256:[0-9a-f]{64}",local_id),"Invalid local image ID")
            trivy(["image","--input",str(archive)],component,exceptions,out/f"trivy-{component}.json",repo)
            sbom=out/f"sbom-{component}.cdx.json"
            command(["syft",f"docker-archive:{archive}","-o",f"cyclonedx-json={sbom}"],repo)
            report=json.loads(sbom.read_text())
            require(report.get("bomFormat")=="CycloneDX" and isinstance(report.get("components"),list) and report["components"],"Missing/empty CycloneDX SBOM")
            save(out/f"build-evidence-{component}.json",{"local_image_id":local_id,"archive_sha256":sha(archive),
                 "sbom_sha256":sha(sbom),"scan_sha256":sha(out/f"trivy-{component}.json")})
    # Detect local tag replacement before publication. Dedicated runner still mandatory.
    for component,tag in images.items():
        expected=json.loads((out/f"build-evidence-{component}.json").read_text())["local_image_id"]
        require(command(["docker","image","inspect","--format","{{.Id}}",tag]).strip()==expected,"Local image changed after scan")

def sign_release(out,record,key_arn,pubkey_hash,env):
    """Cosign keyed OCI signing, no external transparency-log upload. Separate signed evidence."""
    require(re.fullmatch(r"arn:aws:kms:us-east-1:[0-9]{12}:key/[0-9a-f-]+",key_arn),"Approved KMS key ARN required")
    require(re.fullmatch(r"[0-9a-f]{64}",pubkey_hash),"Approved public key SHA256 required")
    kms="awskms:///"+key_arn
    public=out/"signing-public.pem"
    public.write_text(command(["cosign","public-key","--key",kms],env=env))
    require(sha(public)==pubkey_hash,"Signing key differs from approved trust anchor")
    for comp,image in record["images"].items():
        ref=image["repository"]+"@"+image["digest"]
        command(["cosign","sign","--key",kms,"--tlog-upload=false","--yes",ref],env=env)
        command(["cosign","verify","--key",str(public),"--insecure-ignore-tlog=true",ref],env=env)
        save(out/f"signature-{comp}.json",{"reference":ref,"status":"VERIFIED","mode":"KMS key; no Rekor"})
    # Bind exact source commit, image digests and hashes; not an SLSA-level attestation.
    files=["plan.json","preflight.json","tool-versions.json","source-gates.json","trivy-source.json","container-smoke.json","signing-public.pem"]
    for comp in ("frontend","backend"):
        files += [f"{p}-{comp}.{ext}" for p,ext in [("trivy","json"),("sbom","cdx.json"),("build-evidence","json"),("published","json"),("scan","json"),("signature","json")]]
    manifest=out/"security-envelope.json"
    save(manifest,{"schema_version":1,"status":"PASS","release":record,"files":{n:sha(out/n) for n in files}})
    signature=out/"security-envelope.sig"
    command(["cosign","sign-blob","--key",kms,"--tlog-upload=false","--yes","--output-signature",str(signature),str(manifest)],env=env)
    command(["cosign","verify-blob","--key",str(public),"--signature",str(signature),"--insecure-ignore-tlog=true",str(manifest)],env=env)

def verify_envelope(out,public_hash):
    require(re.fullmatch(r"[0-9a-f]{64}",public_hash),"Approved trust anchor required")
    public=out/"signing-public.pem"; envelope=out/"security-envelope.json"
    require(sha(public)==public_hash,"Public key mismatch")
    command(["cosign","verify-blob","--key",str(public),"--signature",str(out/"security-envelope.sig"),"--insecure-ignore-tlog=true",str(envelope)])
    data=json.loads(envelope.read_text()); record=json.loads((out/"release.json").read_text())
    require(data.get("schema_version")==1 and data.get("status")=="PASS" and data.get("release")==record,"Release differs from signed envelope")
    require(record.get("artifact_mode")=="registry-reference","Simulation cannot be published")
    required={"plan.json","preflight.json","tool-versions.json","source-gates.json","trivy-source.json","container-smoke.json","signing-public.pem"}
    for comp in ("frontend","backend"):
        required.update(f"{p}-{comp}.{ext}" for p,ext in [("trivy","json"),("sbom","cdx.json"),("build-evidence","json"),("published","json"),("scan","json"),("signature","json")])
    require(set(data["files"])==required,"Unexpected signed evidence set")
    for name,digest in data["files"].items():
        require(sha(out/name)==digest,"Signed evidence hash mismatch")
    from release_contract import validate
    validate(record)
    return record

if __name__=="__main__":
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="action",required=True)
    s=sub.add_parser("source");s.add_argument("--repo",type=Path,default=ROOT);s.add_argument("--out",type=Path,required=True)
    v=sub.add_parser("verify");v.add_argument("--out",type=Path,required=True);v.add_argument("--public-key-sha256",required=True)
    a=p.parse_args()
    try:
        if a.action=="source":source_scan(a.repo.resolve(),a.out.resolve())
        else:verify_envelope(a.out.resolve(),a.public_key_sha256)
        print("Security gates PASS")
    except (ValueError,OSError,KeyError,TypeError) as e:p.exit(2,f"BLOCKED: {e}\n")
