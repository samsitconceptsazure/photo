#!/usr/bin/env python3
"""Create a traceable release record from an annotated, committed Git tag; no registry calls."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import subprocess
from release_contract import COMPONENTS, PLACEHOLDER, simulated_digest, validate, valid_semver

def git(repo,*args):
    try: return subprocess.check_output(["git","-C",str(repo),*args],text=True,stderr=subprocess.PIPE).strip()
    except subprocess.CalledProcessError as e: raise ValueError(f"Git lookup failed: {args[0]}") from e

def generate(repo,tag,issue,pr,build,source_repository,mode,images=None):
    if not valid_semver(tag): raise ValueError("Invalid SemVer tag")
    if git(repo,"status","--porcelain"): raise ValueError("Working tree must be clean before release")
    if git(repo,"cat-file","-t",f"refs/tags/{tag}")!="tag": raise ValueError("Use an annotated Git release tag")
    sha=git(repo,"rev-parse","HEAD")
    if git(repo,"rev-parse",f"refs/tags/{tag}^{{commit}}")!=sha: raise ValueError("Tag must point at HEAD")
    if git(repo,"show",f"{sha}:VERSION").strip()!=tag[1:]: raise ValueError("Committed VERSION must equal release tag without v")
    # Tag pipelines may be detached. A local/remote main must exist and contain the tagged commit.
    main_ref=None
    for ref in ("refs/remotes/origin/main","refs/heads/main"):
        try: git(repo,"rev-parse","--verify",ref)
        except ValueError: continue
        main_ref=ref; break
    if main_ref is None or git(repo,"merge-base",sha,main_ref)!=sha:
        raise ValueError("Tagged commit must already be on main; fetch approved main")
    if mode=="simulation":
        images={c:{"repository":f"{PLACEHOLDER}/studio-analytics-{c}","digest":simulated_digest(sha,build,c)} for c in COMPONENTS}
    record={"schema_version":1,"version":tag,"source_commit":sha,"issue":issue,"pull_request":pr,"build_number":build,"source_repository":source_repository,"created_at":datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),"artifact_mode":mode,"images":images}
    return validate(record)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path("."))
    p.add_argument("--tag",default=os.getenv("BITBUCKET_TAG"),required=not os.getenv("BITBUCKET_TAG"))
    p.add_argument("--issue",required=True)
    p.add_argument("--pr",type=int,required=True,help="PR ID of merged source change (verify against Bitbucket)")
    p.add_argument("--build",type=int,default=os.getenv("BITBUCKET_BUILD_NUMBER"),required=not os.getenv("BITBUCKET_BUILD_NUMBER"))
    p.add_argument("--source-repository",default=os.getenv("BITBUCKET_REPO_FULL_NAME"),required=not os.getenv("BITBUCKET_REPO_FULL_NAME"))
    p.add_argument("--mode",required=True,choices=["simulation","registry-reference"])
    for c in COMPONENTS:
        p.add_argument(f"--{c}-repository"); p.add_argument(f"--{c}-digest")
    p.add_argument("--output",type=Path,required=True,help="New path outside clean Git checkout; JSON authoritative")
    a=p.parse_args()
    try:
        supplied={c:{"repository":getattr(a,f"{c}_repository"),"digest":getattr(a,f"{c}_digest")} for c in COMPONENTS}
        if a.mode=="simulation" and any(v is not None for entry in supplied.values() for v in entry.values()):
            raise ValueError("Do not supply registry parameters in simulation")
        record=generate(a.repo,a.tag,a.issue,a.pr,a.build,a.source_repository,a.mode,supplied)
        # exclusive creation; do not overwrite existing release evidence
        with a.output.open("x",encoding="utf-8") as f: json.dump(record,f,indent=2,sort_keys=True); f.write("\n")
        print(f"Created {a.output.name}: {record['version']} ({a.mode}); registry and PR provenance not independently verified")
    except (ValueError,OSError) as e: p.exit(2,f"DENIED: {e}\n")
if __name__=="__main__": main()
