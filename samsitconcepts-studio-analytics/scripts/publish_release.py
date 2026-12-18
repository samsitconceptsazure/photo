#!/usr/bin/env python3
"""Build two approved images once, validate them, publish to sandbox ECR and record actual registry digests.

Plan is default (no Docker or AWS calls). No Bitbucket/GitOps push and no Kubernetes API.
Only sandbox us-east-1 BASIC registry scanning is supported in this lab.
"""
import argparse
from fnmatch import fnmatchcase
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
import time

from container_smoke import smoke
from release_contract import COMPONENTS, DIGEST, require, validate
from release_metadata import generate, git
from release_env import render
from security_gate import source_scan, archive_scan, sign_release, command as security_command

ROOT=Path(__file__).resolve().parents[1]
BASE_PATTERN={
 "frontend":re.compile(r"(?:docker\.io/library/)?node:22-bookworm-slim@sha256:[0-9a-f]{64}"),
 "backend":re.compile(r"(?:docker\.io/library/)?python:3\.12-slim-bookworm@sha256:[0-9a-f]{64}"),
}
PREFIX=re.compile(r"studio-analytics-[a-z0-9][a-z0-9-]{1,30}")
ACCOUNT=re.compile(r"[0-9]{12}")
PUSH_DIGEST=re.compile(r"\bdigest:\s*(sha256:[0-9a-f]{64})\b")


def run(args, cwd=ROOT, input_text=None, env=None, missing=None, include_stderr=False):
    try:
        result=subprocess.run(args,cwd=cwd,input=input_text,text=True,capture_output=True,env=env)
    except FileNotFoundError as e:
        raise ValueError(f"Required executable not found: {args[0]}") from e
    if result.returncode:
        if missing and missing in result.stderr:
            return None
        # Never include credential or token output. AWS CLI error class remains useful.
        error=re.search(r"\(([A-Za-z0-9]+Exception|AccessDenied)\)",result.stderr)
        safe_error=error.group(1) if error else f"exit {result.returncode}"
        raise ValueError(f"{args[0]} {args[1]} failed ({safe_error}); inspect a sanitized local log")
    return (result.stdout + ("\n"+result.stderr if include_stderr else "")).strip()


def save(path,obj):
    with path.open("x",encoding="utf-8") as f:
        json.dump(obj,f,indent=2,sort_keys=True);f.write("\n")


def validate_inputs(a):
    require(bool(ACCOUNT.fullmatch(a.account)) and a.account!="000000000000","Explicit approved sandbox AWS account required")
    require(a.profile.strip() and a.profile!="default","Named non-default sandbox profile required")
    require(bool(PREFIX.fullmatch(a.prefix)),"Use dedicated studio-analytics-<suffix> prefix")
    require(1024<=a.port<=65535,"Unprivileged port required")
    require(30<=a.scan_timeout<=1800,"Scan timeout must be 30–1800 seconds")
    require(BASE_PATTERN["frontend"].fullmatch(a.node_base) is not None,"Pin approved Node 22 Debian slim digest")
    require(BASE_PATTERN["backend"].fullmatch(a.python_base) is not None,"Pin approved Python 3.12 Debian slim digest")
    if a.execute:
        require(a.confirm_sandbox==a.account,"Execution requires --confirm-sandbox matching explicitly approved account")
        require(not a.output.exists(),"Evidence output directory must not exist")


def validate_registry(data,names):
    config=data.get("scanningConfiguration",{})
    require(config.get("scanType")=="BASIC","LAB11 automated scan gate supports BASIC only; do not change registry-wide scanning")
    for name in names:
        require(any(rule.get("scanFrequency")=="SCAN_ON_PUSH" and any(
            f.get("filterType")=="WILDCARD" and fnmatchcase(name,f.get("filter",""))
            for f in rule.get("repositoryFilters",[])) for rule in config.get("rules",[])),
            f"Registry scan-on-push filter does not cover {name}")


def validate_repo(data,account,region,name):
    repos=data.get("repositories",[])
    require(len(repos)==1,"Expected exactly one repository")
    repo=repos[0]
    uri=f"{account}.dkr.ecr.{region}.amazonaws.com/{name}"
    require(repo.get("repositoryUri")==uri and repo.get("registryId")==account and repo.get("repositoryName")==name,"Repository identity mismatch")
    require(repo.get("imageTagMutability")=="IMMUTABLE","Repository must be strictly immutable (no exclusions)")
    require(repo.get("encryptionConfiguration",{}).get("encryptionType") in ("AES256","KMS"),"Encryption configuration invalid")
    return repo


def validate_lifecycle(data,name):
    require(data.get("repositoryName")==name,"Lifecycle repository mismatch")
    try:
        rules=json.loads(data["lifecyclePolicyText"])["rules"]
        require(len(rules)==1,"Lab lifecycle must have exactly one untagged expiry rule")
        rule=rules[0]
        sel=rule["selection"]
        require(sel.get("tagStatus")=="untagged" and sel.get("countType")=="sinceImagePushed" and
                sel.get("countUnit")=="days" and type(sel.get("countNumber")) is int and
                7<=sel["countNumber"]<=90 and rule["action"].get("type")=="expire",
                "Lifecycle policy does not preserve tagged release images")
    except (KeyError,TypeError,json.JSONDecodeError) as e:
        raise ValueError("Missing or malformed lifecycle policy") from e

def scan_result(data,digest):
    require(data.get("imageId",{}).get("imageDigest")==digest,"Scan digest mismatch")
    status=data.get("imageScanStatus",{}).get("status")
    if status in ("IN_PROGRESS","PENDING"):
        return None
    require(status=="COMPLETE",f"Scan must complete successfully; status={status}")
    findings=data.get("imageScanFindings")
    require(isinstance(findings,dict) and bool(findings.get("imageScanCompletedAt")),"Missing completed scan evidence")
    counts=findings.get("findingSeverityCounts",{})
    require(isinstance(counts,dict) and all(k in {"INFORMATIONAL","LOW","MEDIUM","HIGH","CRITICAL","UNDEFINED"} and type(v) is int and v>=0 for k,v in counts.items()),"Malformed severity counts")
    return {"status":status,"digest":digest,"completed_at":findings["imageScanCompletedAt"],"severity_counts":counts,
            "pass":counts.get("CRITICAL",0)==0 and counts.get("HIGH",0)==0}


def get_digest(data):
    details=data.get("imageDetails",[])
    require(len(details)==1,"Expected one manifest")
    digest=details[0].get("imageDigest")
    require(isinstance(digest,str) and DIGEST.fullmatch(digest),"Malformed ECR digest")
    return digest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=ROOT)
    p.add_argument("--tag",required=True)
    p.add_argument("--issue",required=True)
    p.add_argument("--pr",type=int,required=True)
    p.add_argument("--build",type=int,required=True)
    p.add_argument("--source-repository",required=True)
    p.add_argument("--account",required=True)
    p.add_argument("--profile",required=True)
    p.add_argument("--prefix",default="studio-analytics-lab")
    p.add_argument("--node-base",required=True)
    p.add_argument("--python-base",required=True)
    p.add_argument("--output",type=Path,required=True,help="New evidence directory OUTSIDE source repo")
    p.add_argument("--port",type=int,default=13000)
    p.add_argument("--scan-timeout",type=int,default=600)
    p.add_argument("--execute",action="store_true")
    p.add_argument("--confirm-sandbox")
    p.add_argument("--secure",action="store_true",help="Module 04 mandatory gates for CI")
    p.add_argument("--signing-key-arn")
    p.add_argument("--public-key-sha256")
    a=p.parse_args()
    out=a.output.resolve()
    repo=a.repo.resolve()
    try:
        validate_inputs(a)
        if a.secure:
            require(a.signing_key_arn and a.public_key_sha256,"Secure release requires KMS signing key and approved public-key hash")
            require(a.signing_key_arn.startswith(f"arn:aws:kms:us-east-1:{a.account}:key/"),"Signing key must be in approved sandbox")
        require(not out.is_relative_to(repo),"Evidence must be outside source repo")
        # Prove clean source tag / VERSION / main ancestry and issue fields before any external action.
        source=generate(repo,a.tag,a.issue,a.pr,a.build,a.source_repository,"simulation")
        sha=source["source_commit"]
        names={c:f"{a.prefix}-{c}" for c in COMPONENTS}
        registry=f"{a.account}.dkr.ecr.us-east-1.amazonaws.com"
        uris={c:f"{registry}/{names[c]}" for c in COMPONENTS}
        plan={"classification":"PLAN ONLY" if not a.execute else "SANDBOX PUBLICATION",
              "security_mode":"M04 signed" if a.secure else "M03 legacy manual (not M04 approved)",
              "release":a.tag,"source_commit":sha,"platform":"linux/amd64","repositories":uris,
              "base_images":{"frontend":a.node_base,"backend":a.python_base},
              "steps":["verify account, repo ownership, scan rules and unused tags","archive approved Git commit",
                       "build independent containers","run local Compose smoke","push immutable tags",
                       "compare push and ECR digest","scan digest fail closed on high/critical","write schema-v1 release record"]}
        print(json.dumps(plan,indent=2))
        if not a.execute:return
        for cmd in ("aws","docker","git"):
            require(shutil.which(cmd),f"Missing required executable: {cmd}")
        # Local tool checks; no cloud changes before all preflight checks.
        run(["docker","info"]);run(["docker","compose","version"])
        docker_context=run(["docker","context","show"])
        endpoint=os.getenv("DOCKER_HOST") if not os.getenv("DOCKER_CONTEXT") else None
        endpoint=endpoint or json.loads(run(["docker","context","inspect",docker_context]))[0]["Endpoints"]["docker"]["Host"]
        require(endpoint.startswith(("unix://","npipe://")),"Only a local Unix/named-pipe Docker daemon is allowed")
        out.mkdir(parents=True,exist_ok=False)
        save(out/"plan.json",plan)
        if a.secure:
            tools = {"gitleaks":["version"],"semgrep":["--version"],"trivy":["--version"],"syft":["version"],"cosign":["version"],"docker":["--version"],"aws":["--version"]}
            save(out/"tool-versions.json",{tool:security_command([tool,*args]).strip() for tool,args in tools.items()})
            with tempfile.TemporaryDirectory(prefix="sia-source-check-") as scan_tmp:
                scan_out=Path(scan_tmp)/"gates"
                source_scan(repo,scan_out)
                for f in scan_out.iterdir():shutil.copy2(f,out/f.name)
        awsenv={**os.environ,"AWS_PAGER":"","AWS_CLI_AUTO_PROMPT":"off"}
        def aws(*args,missing=None,raw=False):
            result=run(["aws","--profile",a.profile,"--region","us-east-1","--no-cli-pager",*args],
                       env=awsenv,missing=missing)
            return result if raw or result is None else json.loads(result)
        identity=aws("sts","get-caller-identity","--output","json")
        require(identity.get("Account")==a.account,"AWS caller account mismatch")
        config=aws("ecr","get-registry-scanning-configuration","--output","json")
        validate_registry(config,names.values())
        for c in COMPONENTS:
            result=aws("ecr","describe-repositories","--repository-names",names[c],"--output","json")
            er=validate_repo(result,a.account,"us-east-1",names[c])
            tags=aws("ecr","list-tags-for-resource","--resource-arn",er["repositoryArn"],"--output","json")
            tags={t["Key"] if "Key" in t else t["key"]:t.get("Value",t.get("value")) for t in tags.get("tags",[])}
            require(tags.get("Project")=="SamsITConcepts-Studio-Analytics" and tags.get("Environment")=="sandbox",
                    "Repository ownership tags missing; verify approved dedicated sandbox")
            validate_lifecycle(aws("ecr","get-lifecycle-policy","--repository-name",names[c],"--output","json"),names[c])
            existing=aws("ecr","describe-images","--repository-name",names[c],"--image-ids",f"imageTag={a.tag}",
                         "--output","json",missing="ImageNotFoundException")
            require(existing is None,f"Tag {a.tag} already exists for {c}; do not overwrite or delete it")
        save(out/"preflight.json",{"account_checked":True,"scan_config":"BASIC SCAN_ON_PUSH","unused_tags":True,
                                  "repository_names":names,"ownership_tags_checked":True,"tagged_retention_checked":True})
        with tempfile.TemporaryDirectory(prefix="sia-m03-release-") as tmp:
            temp=Path(tmp)
            archive=temp/"source.tar"
            # Build exact tracked source, not untracked/ignored developer files.
            subprocess.run(["git","-C",str(repo),"archive","--format=tar","-o",str(archive),sha,"frontend","backend","compose.yaml"],check=True)
            context=temp/"source";context.mkdir()
            with tarfile.open(archive) as tf:tf.extractall(context,filter="data")
            dc=temp/"docker-config";dc.mkdir(mode=0o700)
            # Use the ordinary local Docker context/build configuration for builds.
            # Isolate ECR login to a temporary config; do not override workstation credentials.
            images={c:f"{uris[c]}:{a.tag}" for c in COMPONENTS}
            base={"frontend":("NODE_BASE",a.node_base),"backend":("PYTHON_BASE",a.python_base)}
            for c in COMPONENTS:
                arg,pin=base[c]
                cmd=["docker","build","--platform","linux/amd64","--pull","--tag",images[c],
                     "--build-arg",f"{arg}={pin}","--build-arg",f"APP_VERSION={a.tag[1:]}",
                     "--build-arg",f"GIT_COMMIT={sha}","--build-arg",f"BUILD_NUMBER={a.build}",str(context/c)]
                log=run(cmd,cwd=context,include_stderr=True)
                (out/f"build-{c}.txt").write_text(log+"\n")
                inspected=json.loads(run(["docker","image","inspect",images[c]]))[0]
                require(inspected["Architecture"]=="amd64" and inspected["Os"]=="linux","Image architecture mismatch")
                require(inspected["Config"]["Labels"].get("org.opencontainers.image.revision")==sha,"Image label mismatch")
            expected={"version":a.tag[1:],"git_commit":sha,"build_number":str(a.build)}
            save(out/"container-smoke.json",{"checks":smoke(context/"compose.yaml",images["frontend"],images["backend"],a.port,expected)})
            if a.secure:archive_scan(repo,out,images)
            # Without Docker context env a temporary config uses default local socket. Require explicit local daemon.
            (dc/"config.json").write_text(json.dumps({"auths":{registry:{}}}))
            dcenv={**os.environ,"DOCKER_CONFIG":str(dc),"DOCKER_HOST":endpoint}
            dcenv.pop("DOCKER_CONTEXT",None)
            password=aws("ecr","get-login-password",raw=True)
            require(bool(password),"ECR login token missing")
            run(["docker","login","--username","AWS","--password-stdin",registry],input_text=password+"\n",env=dcenv)
            del password
            verified={}
            for c in COMPONENTS:
                pushed=run(["docker","push",images[c]],env=dcenv)
                matches=PUSH_DIGEST.findall(pushed)
                require(len(set(matches))==1,"Image push did not return one unique manifest digest")
                digest=matches[-1]
                remote=aws("ecr","describe-images","--repository-name",names[c],"--image-ids",f"imageTag={a.tag}","--output","json")
                require(get_digest(remote)==digest,"Registry digest differs from push digest")
                verified[c]={"repository":uris[c],"digest":digest}
                save(out/f"published-{c}.json",{"tag":a.tag,"image":verified[c],"push_digest_verified":True})
            # Both published artifacts exist; only publish release metadata after both pass scans.
            for c in COMPONENTS:
                digest=verified[c]["digest"]
                deadline=time.monotonic()+a.scan_timeout
                while True:
                    raw=aws("ecr","describe-image-scan-findings","--repository-name",names[c],"--image-id",f"imageDigest={digest}",
                            "--no-paginate","--output","json",missing="ScanNotFoundException")
                    summary=scan_result(raw,digest) if raw else None
                    if summary is not None:break
                    require(time.monotonic()<deadline,"Timed out waiting for completed scan")
                    time.sleep(10)
                save(out/f"scan-{c}.json",summary)
                require(summary["pass"],f"{c}: HIGH/CRITICAL OS finding blocks release")
            record=generate(repo,a.tag,a.issue,a.pr,a.build,a.source_repository,"registry-reference",verified)
            require(record["source_commit"]==sha,"Source changed during publication")
            validate(record)
            if a.secure:sign_release(out,record,a.signing_key_arn,a.public_key_sha256,dcenv)
            save(out/"release.json",record)
            with (out/"release.env").open("x",encoding="utf-8") as f:f.write(render(record))
            print("Published two verified digests and release evidence. GitOps update requires separate approval.")
    except (ValueError,OSError,RuntimeError,subprocess.CalledProcessError,KeyError) as e:
        p.exit(2,f"BLOCKED: {e}\nNo automated cleanup of registry tags; inspect partial evidence before retry.\n")

if __name__=="__main__":main()
