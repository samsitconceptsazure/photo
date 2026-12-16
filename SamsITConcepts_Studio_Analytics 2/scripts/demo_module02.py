#!/usr/bin/env python3
"""Offline end-to-end governance exercise using disposable Git repositories.
NEVER use server-side update-ref or this hook on real Bitbucket repositories.
Bitbucket approval is not simulated as an authenticated approval; local maintainer
explicitly advances an ephemeral bare ref after automated policy checks.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from bootstrap_repositories import ROOT, REPOS, setup

def run(cwd,*cmd,deny=False,expected=None):
    r=subprocess.run(cmd,cwd=cwd,text=True,capture_output=True)
    if deny:
        if r.returncode==0:raise RuntimeError("Expected rejection, command succeeded")
        output=r.stderr+"\n"+r.stdout
        if expected and expected not in output:raise RuntimeError("Rejection did not match expected policy: "+output)
        print("EXPECTED REJECTION:", expected or output.strip().splitlines()[-1])
    elif r.returncode!=0:
        raise RuntimeError(f"Command failed: {cmd[0]} {cmd[1:3]}: {r.stderr or r.stdout}")
    return r.stdout.strip()

def git(cwd,*args,deny=False,expected=None):return run(cwd,"git",*args,deny=deny,expected=expected)

HOOK = """#!/bin/sh
# Disposable local demo only; no effect on Bitbucket Cloud.
zero=0000000000000000000000000000000000000000
while read -r old new ref; do
  case "$ref" in
    refs/heads/main) echo 'SIMULATION: direct updates to main forbidden' >&2; exit 1 ;;
    refs/tags/*)
      if [ "$old" != "$zero" ] || [ "$new" = "$zero" ]; then echo 'SIMULATION: release tag changes/deletion forbidden' >&2; exit 1; fi
      if [ "$(git cat-file -t "$new")" != tag ]; then echo 'SIMULATION: annotated release tag required' >&2; exit 1; fi
      if ! git merge-base --is-ancestor "$new^{commit}" refs/heads/main; then echo 'SIMULATION: release must be on main' >&2; exit 1; fi
      ;;
  esac
done
exit 0
"""

def commit(repo,message):
    git(repo,"add",".");git(repo,"commit","-m",message)
    return git(repo,"rev-parse","HEAD")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True,help="New directory for sanitized simulation evidence")
    a=p.parse_args();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    audit=[]
    def event(name,**fields):
        audit.append({"step":name,**fields});print("PASS:",name)
    try:
      with tempfile.TemporaryDirectory(prefix="studio-m02-") as td:
        tmp=Path(td);work=tmp/"work";work.mkdir();server=tmp/"server";server.mkdir()
        for n in REPOS:shutil.copytree(ROOT/n,work/n,ignore=shutil.ignore_patterns(".git","node_modules",".next","__pycache__",".venv","evidence"))
        setup(work,apply=True)
        remote={}
        for n in REPOS:
            r=work/n;git(r,"config","user.name","Local Training User");git(r,"config","user.email","training@example.invalid")
            sha=commit(r,"SIA-5: initialize training repository")
            bare=server/(n+".git");git(server,"init","--bare","--initial-branch=main",str(bare));remote[n]=bare
            git(r,"remote","add","origin",str(bare));git(r,"push","-u","origin","main")
            hook=bare/"hooks/pre-receive";hook.write_text(HOOK);hook.chmod(0o755)
            event("independent private-local repository initialized",repository=n,initial_commit=sha,classification="local bare repo, not Bitbucket")
        app=work/REPOS[0];go=work/REPOS[1];infra=work/REPOS[2]
        def pr(repo,branch,issue,check):
            base=git(repo,"rev-parse","main");src=git(repo,"rev-parse","HEAD")
            git(repo,"push","-u","origin",branch)
            if repo==app and not any(e["step"]=="direct main push rejected" for e in audit):
                git(repo,"push","origin","HEAD:refs/heads/main",deny=True,expected="SIMULATION: direct updates to main forbidden");event("direct main push rejected",source_commit=src)
            result=json.loads(run(repo,sys.executable,"scripts/"+check,"--branch",branch,"--destination","main","--source",src,"--base",base))
            event("PR content gate passed",repository=repo.name,branch=branch,source=src,base=base,policy=result)
            # Separation is only simulated in disposable server. Cannot bypass Bitbucket.
            git(server,"--git-dir="+str(remote[repo.name]),"update-ref","refs/heads/main",src,base)
            git(repo,"switch","main");git(repo,"pull","--ff-only","origin","main")
            event("simulated maintainer fast-forward",repository=repo.name,commit=src,approval="NOT authenticated; offline exercise only")
            return src
        def make_release(version,build):
            issue="SIA-7";branch=f"feature/{issue}-release-{build}"
            git(app,"switch","-c",branch);(app/"VERSION").write_text(version[1:]+"\n")
            (app/"docs"/"DEMO-NOTE.md").write_text(f"Fictional change for {version}\n")
            commit(app,f"{issue}: prepare training release {version}")
            sha=pr(app,branch,issue,"validate_pr.py")
            git(app,"tag","-a",version,"-m",f"SIMULATION {version}");git(app,"push","origin",version)
            git(app,"push","origin",":refs/tags/"+version,deny=True,expected="SIMULATION: release tag changes/deletion forbidden");event("release tag deletion rejected",tag=version)
            release=out/f"release-{build}.json"
            run(app,sys.executable,"scripts/release_metadata.py","--tag",version,"--issue",issue,"--pr",str(build),"--build",str(build),"--source-repository","training/samsitconcepts-studio-analytics","--mode","simulation","--output",str(release))
            run(app,sys.executable,"scripts/release_env.py",str(release),"--output",str(out/f"release-{build}.env"))
            event("release traceability record generated",version=version,source_commit=sha,build=build,artifact_mode="simulation")
            return release
        def promote(env,rec,seq):
            branch=f"promotion/SIA-8-{env}-{seq}";git(go,"switch","-c",branch)
            cmd=[sys.executable,"scripts/gitops_release.py","promote","--env",env,"--evidence",f"SIM:example-{env}-{seq}"]
            if env=="dev":cmd+=["--release",str(rec)]
            run(go,*cmd);commit(go,f"SIA-8: propose {env} release {seq}")
            return pr(go,branch,"SIA-8","validate_gitops_change.py")
        # Infra is a separate repository; validate a local harmless docs PR.
        branch="chore/SIA-5-owner-notes";git(infra,"switch","-c",branch)
        (infra/"docs"/"DEMO-NOTE.md").write_text("Local-only infrastructure ownership note. No Terraform apply.\n")
        commit(infra,"SIA-5: note sandbox ownership");pr(infra,branch,"SIA-5","validate_pr.py")
        release1=make_release("v0.1.1",101)
        # Negative skip QA: no release has been selected.
        run(go,sys.executable,"scripts/gitops_release.py","promote","--env","prod","--evidence","SIM:skip",deny=True,expected="Upstream not initialized");event("skipping upstream denied")
        for env in ("dev","qa","prod"): oldprod=promote(env,release1,1)
        first=json.loads(release1.read_text())
        for env in ("dev","qa","prod"):
            assert json.loads((go/"overlays"/env/"release-lock.json").read_text())["release"]==first
        event("first release exact digest pair preserved in DEV QA PROD simulation",first_prod_revision=oldprod,images=first["images"])
        release2=make_release("v0.1.2",102)
        for env in ("dev","qa","prod"): newprod=promote(env,release2,2)
        second=json.loads(release2.read_text())
        for env in ("dev","qa","prod"):
            assert json.loads((go/"overlays"/env/"release-lock.json").read_text())["release"]==second
        event("second release promoted unchanged",second_prod_revision=newprod,images=second["images"])
        branch="rollback/SIA-8-prod-restore";git(go,"switch","-c",branch)
        run(go,sys.executable,"scripts/gitops_release.py","rollback","--env","prod","--previous",oldprod,"--evidence","SIM:approved-example-rollback")
        commit(go,"SIA-8: propose rollback to historical record");rolled=pr(go,branch,"SIA-8","validate_gitops_change.py")
        assert json.loads((go/"overlays/prod/release-lock.json").read_text())["release"]==first
        assert json.loads((go/"overlays/qa/release-lock.json").read_text())["release"]==second
        event("production simulation desired state restored only",rollback_commit=rolled,previous_prod_revision=oldprod,images=first["images"])
        for env in ("dev","qa","prod"):
            shutil.copy2(go/"overlays"/env/"release-lock.json",out/f"final-{env}-release-lock.json")
        (out/"gitops-history.txt").write_text(git(go,"log","--oneline","--all","--decorate")+"\n")
      (out/"demo-audit.json").write_text(json.dumps({"classification":"OFFLINE SIMULATION: no Bitbucket, ECR, Argo or EKS connection; no actual approvals", "events":audit},indent=2)+"\n")
      print(f"Complete: {len(audit)} recorded events; disposable repositories deleted; evidence in {out.name}")
    except Exception as e:
      p.exit(1,f"FAIL: {e}\n")
if __name__=="__main__":main()
