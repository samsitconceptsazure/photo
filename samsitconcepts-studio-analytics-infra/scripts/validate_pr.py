#!/usr/bin/env python3
"""Validate proposed PR metadata and commits; actual approvals must be enforced by Bitbucket."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

ISSUE=r"[A-Z][A-Z0-9]{1,9}-[1-9][0-9]*"
BRANCH=re.compile(rf"(?P<kind>feature|bugfix|hotfix|chore|promotion|rollback)/(?P<issue>{ISSUE})-[a-z0-9]+(?:-[a-z0-9]+)*")
SHA=re.compile(r"[0-9a-f]{40}")

def git(repo,*args):
    try:
        return subprocess.check_output(["git","-C",str(repo),*args],text=True,stderr=subprocess.PIPE).strip()
    except subprocess.CalledProcessError as ex:
        raise ValueError(f"Git lookup failed: {' '.join(args[:2])}; verify full clone and commit hashes") from ex

def validate(repo, branch, destination, source, base):
    match=BRANCH.fullmatch(branch or "")
    if not match: raise ValueError("Use feature|bugfix|hotfix|chore|promotion|rollback/ISSUE-number-kebab-case")
    if destination!="main": raise ValueError("PR must target main")
    for name, value in (("source",source),("base",base)):
        if not SHA.fullmatch(value or ""): raise ValueError(f"{name} must be a full 40-character Git SHA")
        if git(repo,"cat-file","-t",value)!="commit": raise ValueError(f"{name} must refer to a commit")
    if git(repo,"merge-base",base,source)!=base:
        raise ValueError("Source has not incorporated current destination; rebase on main and request fresh review")
    commits=git(repo,"rev-list",f"{base}..{source}").splitlines()
    if not commits: raise ValueError("No new commits")
    issue=match["issue"]
    for commit in commits:
        parents=git(repo,"show","-s","--format=%P",commit).split()
        if len(parents)>1: raise ValueError("Merge commits in source range are disallowed; use a linear PR branch")
        subject=git(repo,"show","-s","--format=%s",commit)
        if not re.fullmatch(re.escape(issue)+r": \S.*",subject):
            raise ValueError(f"Commit {commit[:12]} must start '{issue}: ' followed by a description")
    return {"result":"PASS","branch":branch,"destination":destination,"issue":issue,"source_commit":source,"destination_commit":base,"validated_commits":len(commits),"scope":"local content policy; not approval or merge authorization"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path("."))
    p.add_argument("--branch",default=os.getenv("BITBUCKET_BRANCH"))
    p.add_argument("--destination",default=os.getenv("BITBUCKET_PR_DESTINATION_BRANCH"))
    p.add_argument("--source",default=os.getenv("BITBUCKET_COMMIT"))
    p.add_argument("--base",default=os.getenv("BITBUCKET_PR_DESTINATION_COMMIT"))
    a=p.parse_args()
    try: print(json.dumps(validate(a.repo,a.branch,a.destination,a.source,a.base),indent=2))
    except ValueError as e: p.exit(2,f"DENIED: {e}\n")
if __name__=="__main__": main()
