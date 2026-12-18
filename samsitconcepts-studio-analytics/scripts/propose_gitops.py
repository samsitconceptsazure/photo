#!/usr/bin/env python3
"""Verify signed release evidence; open a DEV-only Bitbucket PR, never merge/sync."""
import argparse,json,os,re,subprocess,sys,tempfile,urllib.request
from pathlib import Path
from security_gate import verify_envelope,require,command,sha

ROOT=Path(__file__).resolve().parents[1]

def proposal(repo,release,record,evidence,env):
    issue=record["issue"]; branch=f"promotion/{issue}-release-{record['build_number']}"
    base=command(["git","rev-parse","HEAD"],repo,env).strip()
    command(["git","switch","-c",branch],repo,env)
    command([sys.executable,"scripts/gitops_release.py","promote","--env","dev","--release",str(release),"--evidence",evidence],repo,env)
    command(["git","add","overlays/dev/release-lock.json"],repo,env)
    command(["git","-c","user.name=Studio Analytics CI","-c","user.email=ci@example.invalid","commit","-m",f"{issue}: propose verified sandbox release"],repo,env)
    head=command(["git","rev-parse","HEAD"],repo,env).strip()
    command([sys.executable,"scripts/validate_gitops_change.py","--branch",branch,"--destination","main","--source",head,"--base",base],repo,env)
    require(command(["git","diff","--name-only",base,head],repo,env).strip()=="overlays/dev/release-lock.json","Only DEV lock may change")
    return branch

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evidence-dir",type=Path,default=ROOT/"ci-evidence/release")
    p.add_argument("--workspace",default=os.getenv("GITOPS_WORKSPACE"))
    p.add_argument("--repository",default=os.getenv("GITOPS_REPOSITORY"))
    p.add_argument("--public-key-sha256",default=os.getenv("CI_PUBLIC_KEY_SHA256"))
    p.add_argument("--execute",action="store_true")
    a=p.parse_args()
    require(a.workspace and re.fullmatch(r"[a-z0-9][a-z0-9_-]*",a.workspace),"Approved workspace required")
    require(a.repository=="samsitconcepts-studio-analytics-gitops","Only dedicated GitOps repo is allowed")
    record=verify_envelope(a.evidence_dir.resolve(),a.public_key_sha256 or "")
    evidence=f"EVIDENCE:build-{record['build_number']}-{sha(a.evidence_dir/'security-envelope.json')[:12]}"
    print(f"Verified release {record['version']}; DEV-only proposal to {a.workspace}/{a.repository}; no sync")
    if not a.execute:return
    require(os.getenv("BITBUCKET_BRANCH")=="main","Remote proposal restricted to protected main")
    require(os.getenv("GITOPS_REPO_TOKEN"),"Scoped GitOps repo token required")
    with tempfile.TemporaryDirectory(prefix="sia-gitops-") as tmp:
        tmp=Path(tmp); repo=tmp/"repo"; ask=tmp/"askpass"
        ask.write_text('#!/bin/sh\ncase "$1" in *Username*) printf "%s\\n" x-token-auth;; *) printf "%s\\n" "$GITOPS_REPO_TOKEN";; esac\n')
        ask.chmod(0o700)
        env={**os.environ,"GIT_ASKPASS":str(ask),"GIT_TERMINAL_PROMPT":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null"}
        url=f"https://bitbucket.org/{a.workspace}/{a.repository}.git"
        command(["git","-c","credential.helper=","clone","--branch","main",url,str(repo)],env=env)
        branch=proposal(repo,(a.evidence_dir/"release.json").resolve(),record,evidence,env)
        require(not command(["git","ls-remote","--heads","origin",f"refs/heads/{branch}"],repo,env).strip(),"Proposal branch exists; inspect before retry")
        command(["git","-c","credential.helper=","push","origin",f"HEAD:refs/heads/{branch}"],repo,env)
        body={"title":f"{record['issue']}: DEV {record['version']}","description":f"Signed release evidence: {evidence}. Independent verification and approval required.",
              "source":{"branch":{"name":branch}},"destination":{"branch":{"name":"main"}},"close_source_branch":True}
        request=urllib.request.Request(f"https://api.bitbucket.org/2.0/repositories/{a.workspace}/{a.repository}/pullrequests",
            data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+os.environ["GITOPS_REPO_TOKEN"],"Content-Type":"application/json"},method="POST")
        # Never log request or response on failure. Branch may remain; inspect manually.
        with urllib.request.urlopen(request,timeout=30) as response: result=json.load(response)
        require(type(result.get("id")) is int,"PR response missing ID")
        print(f"Opened DEV PR #{result['id']}; reviewer approval required.")
if __name__=="__main__":
    try:main()
    except (ValueError,OSError,KeyError,TypeError) as e:
        # HTTP errors contain URL only (never Authorization header), avoid arbitrary external messages.
        print("BLOCKED: DEV proposal failed; inspect sanitized diagnostics and any existing branch.",file=sys.stderr);sys.exit(2)
