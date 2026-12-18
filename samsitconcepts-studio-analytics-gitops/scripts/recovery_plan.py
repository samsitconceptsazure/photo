#!/usr/bin/env python3
"""Read-only incident disposition and historical digest rollback plan; never mutates Git or DB."""
import argparse
import json
from pathlib import Path
from gitops_release import read_lock, prior, require
from validate_pr import git
from release_contract import ISSUE, SHA, matches
from release_assurance import digest

KINDS = ("application", "configuration", "database-migration", "external-service")


def plan(repo, env, review):
    require(set(review) == {"incident","category","previous_revision","promotion_frozen","db_compatibility",
            "previous_release_approved","digests_retained","evidence_ref"}, "Incomplete recovery review")
    require(matches(ISSUE,review["incident"]) and review["category"] in KINDS and review["promotion_frozen"] is True,
            "Incident/category and independently verified promotion freeze required")
    require(isinstance(review["evidence_ref"],str) and review["evidence_ref"].startswith("EVIDENCE:"), "Recovery evidence reference required")
    current = read_lock(repo,env)
    require(current["release"] is not None, "No initialized release")
    common={"incident":review["incident"],"environment":env,"category":review["category"],"current_lock_sha256":digest(current)}
    if review["category"] != "application":
        return {**common,"disposition":{
            "configuration":"REVIEWED_CONFIG_REVERT_REBUILD_TRUSTED_CMP",
            "database-migration":"DBA_ASSESS_TRANSACTION_AND_RESTORE_TO_NEW_CLUSTER_IF_APPROVED",
            "external-service":"DEPENDENCY_OWNER_REMEDIATE_OR_APPROVED_DEGRADE"
        }[review["category"]],"gitops_rollback":"NOT_AUTHORIZED","data_restore":"SEPARATE_DECISION"}
    require(review["db_compatibility"] == "VERIFIED_COMPATIBLE" and review["previous_release_approved"] is True
            and review["digests_retained"] is True and matches(SHA,review["previous_revision"]), "Historical approval, retention and schema compatibility required")
    require(not git(repo,"status","--porcelain"),"Uncommitted changes; stop")
    r = prior(repo,review["previous_revision"],git(repo,"rev-parse","HEAD"),env)
    require(r["artifact_mode"] == "registry-reference" and r != current["release"], "Prior distinct registry release required")
    return {**common,"disposition":"PROPOSE_LOCK_ROLLBACK_ONLY","previous_revision":review["previous_revision"],
            "previous_release_sha256":digest(r),"images":r["images"],"evidence_ref":review["evidence_ref"],
            "next":"Create protected PR with gitops_release.py rollback; require M09 recovery approval and full Argo sync",
            "data_restore":"NOT_PERFORMED"}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path("."));p.add_argument("--env",choices=("dev","qa","prod"),required=True)
    p.add_argument("--review",type=Path,required=True);a=p.parse_args()
    try:print(json.dumps(plan(a.repo,a.env,json.loads(a.review.read_text())),indent=2))
    except (ValueError,OSError,KeyError,TypeError) as exc:p.exit(2,"BLOCKED: "+(str(exc) if isinstance(exc,ValueError) else type(exc).__name__)[:200]+"\n")
