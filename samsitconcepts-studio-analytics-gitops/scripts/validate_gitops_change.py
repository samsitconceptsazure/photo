#!/usr/bin/env python3
"""Check a candidate PR's release-lock change against committed destination state."""
import argparse,json,os
from pathlib import Path
from validate_pr import validate as validate_pr, git, BRANCH
from gitops_release import ENVS, UPSTREAM, path, check_all, prior, require

def validate_change(repo,branch,destination,source,base):
    result=validate_pr(repo,branch,destination,source,base)
    old=check_all(repo,base)
    new=check_all(repo,source)
    changed=set(git(repo,"diff","--name-only","--no-renames",base,source).splitlines())
    locks={path(env):env for env in ENVS}
    touched=changed.intersection(locks)
    kind=BRANCH.fullmatch(branch)["kind"]
    if kind not in ("promotion","rollback"):
        require(not touched,"Only promotion or rollback branches may change a release lock")
        return {**result,"gitops":"no release-lock changes; ordinary config still requires review"}
    require(len(changed)==1 and len(touched)==1,"Promotion/rollback must change exactly one environment release lock and nothing else")
    env=locks[next(iter(touched))]
    curr,newrec=old[env]["release"],new[env]["release"]
    change=new[env]["change"]
    require(newrec is not None and newrec!=curr,"Must change to a valid different release")
    if kind=="promotion":
        require(change["action"]=="promote","Action must be promote")
        if env!="dev":
            require(old[UPSTREAM[env]]["release"]==newrec,"Promotion must copy exact upstream release record from destination")
    else:
        require(change["action"]=="rollback" and curr is not None,"Action must be rollback and prior release must exist")
        require(prior(repo,change["previous_revision"],base,env)==newrec,"Rollback record does not match historical release from same environment")
    return {**result,"gitops":f"{kind} {env} validated","release":newrec["version"],"artifact_mode":newrec["artifact_mode"]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path("."))
    p.add_argument("--branch",default=os.getenv("BITBUCKET_BRANCH"))
    p.add_argument("--destination",default=os.getenv("BITBUCKET_PR_DESTINATION_BRANCH"))
    p.add_argument("--source",default=os.getenv("BITBUCKET_COMMIT"))
    p.add_argument("--base",default=os.getenv("BITBUCKET_PR_DESTINATION_COMMIT"))
    a=p.parse_args()
    try: print(json.dumps(validate_change(a.repo,a.branch,a.destination,a.source,a.base),indent=2))
    except (ValueError,OSError) as e: p.exit(2,f"DENIED: {e}\n")
if __name__=="__main__": main()
