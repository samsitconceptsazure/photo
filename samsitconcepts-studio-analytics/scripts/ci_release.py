#!/usr/bin/env python3
"""Sandbox-only Bitbucket manual release. AWS alone establishes token authenticity."""
import base64,hashlib,json,os,re,subprocess,sys,tempfile,time
from pathlib import Path
from security_gate import require,command

ROOT=Path(__file__).resolve().parents[1]
UUID=r"\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}"
SLUG=r"[a-z0-9][a-z0-9_-]{0,62}"

def claims_check(token,issuer,audience,repo,environment,now=None):
    """Sanity check only, never authorization; STS verifies signature and IAM trust."""
    require(re.fullmatch(UUID,repo) and re.fullmatch(UUID,environment),"Invalid UUID configuration")
    try:
        parts=token.split("."); require(len(parts)==3 and all(parts),"Malformed JWT")
        payload=parts[1]; data=json.loads(base64.urlsafe_b64decode(payload+"="*(-len(payload)%4)))
    except Exception as e:raise ValueError("Malformed OIDC token") from e
    now=time.time() if now is None else now
    require(data.get("iss")==issuer and data.get("aud")==audience,"Issuer/audience mismatch")
    require(re.fullmatch(re.escape(repo)+":"+re.escape(environment)+":"+UUID,data.get("sub","")),"Repository/environment subject mismatch")
    require(type(data.get("exp")) is int and type(data.get("iat")) is int and data["iat"]<=now+60 and data["exp"]>now+30 and data["exp"]>data["iat"],"Expired or invalid OIDC token timing")
    if "nbf" in data:require(type(data["nbf"]) is int and data["nbf"]<=now,"Token not yet valid")
    return True

def preflight(e):
    required=("BITBUCKET_STEP_OIDC_TOKEN","BITBUCKET_BRANCH","BITBUCKET_COMMIT","BITBUCKET_REPO_UUID",
              "BITBUCKET_BUILD_NUMBER","BITBUCKET_REPO_FULL_NAME","CI_WORKSPACE","CI_WORKSPACE_UUID",
              "CI_REPO_UUID","CI_DEPLOYMENT_UUID","CI_ROLE_ARN","CI_ACCOUNT","CI_PREFIX","CI_SIGNING_KEY_ARN",
              "CI_PUBLIC_KEY_SHA256","NODE_BASE","PYTHON_BASE","RELEASE_TAG","RELEASE_ISSUE","RELEASE_PR")
    require(all(e.get(k) for k in required),"Missing approved pipeline configuration")
    require(e["BITBUCKET_BRANCH"]=="main" and e["BITBUCKET_REPO_UUID"]==e["CI_REPO_UUID"],"Wrong branch or repository")
    require(re.fullmatch(SLUG,e["CI_WORKSPACE"]) and re.fullmatch(UUID,e["CI_WORKSPACE_UUID"]),"Invalid workspace configuration")
    require(e["BITBUCKET_REPO_FULL_NAME"].startswith(e["CI_WORKSPACE"]+"/"),"Unexpected workspace")
    require(re.fullmatch(r"[0-9]{12}",e["CI_ACCOUNT"]) and e["CI_ACCOUNT"]!="000000000000","Approved sandbox account required")
    role=re.fullmatch(r"arn:aws:iam::"+e["CI_ACCOUNT"]+r":role/([A-Za-z0-9+=,.@_-]{1,64})",e["CI_ROLE_ARN"])
    require(role is not None and role[1]==e["CI_PREFIX"]+"-ci","Wrong named CI role")
    require(e["BITBUCKET_COMMIT"]==command(["git","rev-parse","HEAD"],ROOT).strip(),"Commit mismatch")
    issuer=f"https://api.bitbucket.org/2.0/workspaces/{e['CI_WORKSPACE']}/pipelines-config/identity/oidc"
    audience="ari:cloud:bitbucket::workspace/"+e["CI_WORKSPACE_UUID"].strip("{}")
    claims_check(e["BITBUCKET_STEP_OIDC_TOKEN"],issuer,audience,e["CI_REPO_UUID"],e["CI_DEPLOYMENT_UUID"])
    return role[1]

def clean_env(source,work):
    e={k:v for k,v in source.items() if not k.startswith("AWS_") and k!="BITBUCKET_STEP_OIDC_TOKEN"}
    # Restricted runner should also prohibit untrusted global Git/Docker configuration.
    e.update(AWS_CONFIG_FILE=str(work/"config"),AWS_SHARED_CREDENTIALS_FILE=str(work/"credentials"),
             AWS_PROFILE="sia-ci",AWS_DEFAULT_REGION="us-east-1",AWS_REGION="us-east-1",
             AWS_SDK_LOAD_CONFIG="1",AWS_EC2_METADATA_DISABLED="true",AWS_PAGER="",AWS_CLI_AUTO_PROMPT="off",
             AWS_IGNORE_CONFIGURED_ENDPOINT_URLS="true")
    return e

def host_e2e_gate(root,e):
    d=root/"ci-evidence/e2e"
    files=[d/"host-e2e.json",d/"host-smoke.txt"]
    require(all(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=1048576 for p in files),"Missing host E2E evidence")
    report=json.loads(files[0].read_text())
    require(report=={"schema_version":1,"scope":"loopback-host","status":"PASS","commit":e["BITBUCKET_COMMIT"],
                     "build":e["BITBUCKET_BUILD_NUMBER"],"log_sha256":hashlib.sha256(files[1].read_bytes()).hexdigest()},
            "Host E2E evidence not bound to current pipeline/commit")

def main():
    e=os.environ; role=preflight(e)
    host_e2e_gate(ROOT,e)
    target=ROOT/"ci-evidence"/"release"
    require(not target.exists(),"Release artifact already exists")
    with tempfile.TemporaryDirectory(prefix="sia-ci-identity-") as tmp:
        work=Path(tmp); token=work/"token"; token.write_text(e["BITBUCKET_STEP_OIDC_TOKEN"]);token.chmod(0o600)
        cfg=work/"config"; cfg.write_text(f"[profile sia-ci]\nrole_arn = {e['CI_ROLE_ARN']}\nweb_identity_token_file = {token}\nrole_session_name = sia-build-{int(e['BITBUCKET_BUILD_NUMBER'])}\nregion = us-east-1\n");cfg.chmod(0o600)
        (work/"credentials").touch(mode=0o600)
        env=clean_env(e,work)
        identity=json.loads(command(["aws","--profile","sia-ci","sts","get-caller-identity","--output","json"],env=env))
        require(identity.get("Account")==e["CI_ACCOUNT"] and identity.get("Arn","").startswith(f"arn:aws:sts::{e['CI_ACCOUNT']}:assumed-role/{role}/"),"Unexpected AWS caller")
        out=work/"release"
        args=[sys.executable,str(ROOT/"scripts/publish_release.py"),"--tag",e["RELEASE_TAG"],"--issue",e["RELEASE_ISSUE"],
            "--pr",e["RELEASE_PR"],"--build",e["BITBUCKET_BUILD_NUMBER"],"--source-repository",e["BITBUCKET_REPO_FULL_NAME"],
            "--account",e["CI_ACCOUNT"],"--profile","sia-ci","--prefix",e["CI_PREFIX"],"--node-base",e["NODE_BASE"],
            "--python-base",e["PYTHON_BASE"],"--output",str(out),"--execute","--confirm-sandbox",e["CI_ACCOUNT"],
            "--secure","--signing-key-arn",e["CI_SIGNING_KEY_ARN"],"--public-key-sha256",e["CI_PUBLIC_KEY_SHA256"]]
        # Capture no raw build logs on failure; publish only sanitized summaries.
        try: command(args,ROOT,env)
        finally:
            if out.exists():
                target.mkdir(parents=True,exist_ok=False)
                for f in out.iterdir():
                    if f.is_file() and f.suffix in {".json",".sig",".pem",".env"}:
                        (target/f.name).write_bytes(f.read_bytes())
        require((target/"release.json").exists() and (target/"security-envelope.sig").exists(),"No approved release produced")
        print("Signed sandbox release evidence created; GitOps requires separate PR.")

if __name__=="__main__":
    try: main()
    except (ValueError,OSError,KeyError,TypeError) as e:sys.exit(f"BLOCKED: {e}")
