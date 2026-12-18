#!/usr/bin/env python3
"""Update only release lock JSON; does not deploy or assert approval."""
import argparse
import json
import os
from pathlib import Path
import re
import tempfile
from release_contract import validate as validate_release, require, SHA, matches
from validate_pr import git

ENVS=("dev","qa","prod")
UPSTREAM={"dev":"app","qa":"dev","prod":"qa"}
LOCK_FIELDS={"schema_version","environment","release","change"}
CHANGE_FIELDS={"action","source","evidence_ref","previous_revision"}
REF=re.compile(r"(SIM|EVIDENCE):[A-Za-z0-9][A-Za-z0-9._/-]{0,127}")

def path(env):
    require(env in ENVS,"Invalid environment")
    return f"overlays/{env}/release-lock.json"

def load_json(raw):
    try: return json.loads(raw)
    except json.JSONDecodeError as e: raise ValueError("Invalid JSON release lock") from e

def check_lock(obj,env):
    require(isinstance(obj,dict) and set(obj)==LOCK_FIELDS,"Unexpected lock fields")
    require(type(obj["schema_version"]) is int and obj["schema_version"]==1,"Invalid schema version")
    require(obj["environment"]==env,"Environment mismatch")
    r,c=obj["release"],obj["change"]
    if r is None:
        require(c is None,"Uninitialized lock must have no change")
        return obj
    validate_release(r)
    require(isinstance(c,dict) and set(c)==CHANGE_FIELDS,"Invalid change record")
    require(matches(REF,c["evidence_ref"]),"Require a non-secret evidence reference")
    prefix="SIM:" if r["artifact_mode"]=="simulation" else "EVIDENCE:"
    require(c["evidence_ref"].startswith(prefix),"Evidence reference mode mismatch")
    if c["action"]=="promote":
        require(c["source"]==UPSTREAM[env] and c["previous_revision"] is None,"Incorrect promotion source")
    elif c["action"]=="rollback":
        require(c["source"]=="history" and matches(SHA,c["previous_revision"]),"Rollback needs historical commit")
    else: raise ValueError("Unknown action")
    return obj

def read_lock(repo,env,revision=None):
    data=git(repo,"show",f"{revision}:{path(env)}") if revision else (repo/path(env)).read_text()
    return check_lock(load_json(data),env)

def check_all(repo,revision=None):
    return {env:read_lock(repo,env,revision) for env in ENVS}

def prior(repo,revision,base,env):
    require(matches(SHA,revision),"Use a full Git revision for rollback")
    require(revision!=base and git(repo,"merge-base",base,revision)==revision,"Rollback source must be an older ancestor of the destination")
    record=read_lock(repo,env,revision)["release"]
    require(record is not None,"Cannot roll back to uninitialized state")
    return record

def new_lock(repo,env,action,evidence,record_file=None,revision=None):
    require(not git(repo,"status","--porcelain"),"Commit or discard unrelated changes first")
    head=git(repo,"rev-parse","HEAD")
    current=read_lock(repo,env)["release"]
    if action=="promote":
        if env=="dev":
            require(record_file is not None,"DEV requires application release JSON")
            record=validate_release(load_json(record_file.read_text()))
        else:
            require(record_file is None,"QA/PROD must copy upstream environment lock, not rebuild or supply a record")
            record=read_lock(repo,UPSTREAM[env])["release"]
            require(record is not None,"Upstream not initialized")
        source=UPSTREAM[env]
        require(revision is None,"Promotion does not take historical revision")
    elif action=="rollback":
        require(record_file is None,"Rollback reads history only")
        require(current is not None,"Cannot roll back uninitialized target")
        record=prior(repo,revision,head,env)
        source="history"
    else: raise ValueError("Unknown action")
    require(current!=record,"No release change")
    return check_lock({"schema_version":1,"environment":env,"release":record,"change":{"action":action,"source":source,"evidence_ref":evidence,"previous_revision":revision}},env)

def write_lock(repo,env,obj):
    target=repo/path(env)
    if target.is_symlink() or target.parent.is_symlink() or (repo/"overlays").is_symlink() or target.parent.resolve() != (repo.resolve()/"overlays"/env):
        raise ValueError("Unexpected release-lock path")
    fd,tmp=tempfile.mkstemp(prefix=".release-lock-",dir=target.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f: json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
        os.chmod(tmp,0o644)
        os.replace(tmp,target)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path("."))
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("validate",help="Validate working-tree lock structure only")
    for name in ("promote","rollback"):
        q=sub.add_parser(name)
        q.add_argument("--env",choices=ENVS,required=True)
        q.add_argument("--evidence",required=True,help="SIM:fictional-id or EVIDENCE:approved-record-id; not an approval token")
        if name=="promote": q.add_argument("--release",type=Path)
        else: q.add_argument("--previous",required=True)
    a=p.parse_args()
    try:
        if a.action=="validate":
            for e,obj in check_all(a.repo).items():
                r=obj["release"]; print(f"{e}: {r['version']} ({r['artifact_mode']})" if r else f"{e}: uninitialized")
        else:
            obj=new_lock(a.repo,a.env,a.action,a.evidence,getattr(a,"release",None),getattr(a,"previous",None))
            write_lock(a.repo,a.env,obj)
            print(f"Changed only {path(a.env)}; review diff, commit, open PR; NO sync performed")
    except (ValueError,OSError) as e: p.exit(2,f"DENIED: {e}\n")
if __name__=="__main__": main()
