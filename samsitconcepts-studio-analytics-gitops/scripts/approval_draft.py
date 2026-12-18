#!/usr/bin/env python3
"""Create an UNAPPROVED review draft from exact Git lock and trusted config."""
import argparse,json
from pathlib import Path
from argocd_generate import digest,config_fingerprint
from gitops_release import read_lock,require

def draft(repo,trusted,env,ticket):
    lock=read_lock(repo,env)
    require(lock["release"] and lock["release"]["artifact_mode"]=="registry-reference","Actual registry record required")
    require(config_fingerprint(repo)==config_fingerprint(trusted),"Config differs from reviewed CMP bundle")
    return {"schema_version":1,"environment":env,"decision":"PENDING","lock_sha256":digest(lock),"config_sha256":config_fingerprint(trusted),"change_ticket":ticket,"evidence_ref":lock["change"]["evidence_ref"],"upstream_validation":"PENDING","reviewers":[]}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path("."));p.add_argument("--trusted",type=Path,required=True);p.add_argument("--env",choices=("dev","qa","prod"),required=True);p.add_argument("--ticket",required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    try:
        value=draft(a.repo,a.trusted,a.env,a.ticket)
        with a.out.open("x") as f:json.dump(value,f,indent=2)
    except (ValueError,OSError,KeyError) as e:p.exit(2,f"BLOCKED: {e}\n")
    print("PENDING draft created: never an approval. Independent evidence custodian reviews before publication.")
