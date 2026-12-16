#!/usr/bin/env python3
"""Export a validated non-secret JSON record as simple release.env, not shell commands."""
import argparse,json
from pathlib import Path
from release_contract import validate,COMPONENTS
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("record",type=Path)
p.add_argument("--output",type=Path,required=True)
a=p.parse_args()
try:
    r=validate(json.loads(a.record.read_text()))
    fields={"APP_VERSION":r["version"][1:],"GIT_COMMIT":r["source_commit"],"BUILD_NUMBER":r["build_number"],"JIRA_ISSUE":r["issue"],"PULL_REQUEST":r["pull_request"],"ARTIFACT_MODE":r["artifact_mode"]}
    for c in COMPONENTS:
        fields[c.upper()+"_IMAGE"]=r["images"][c]["repository"]+"@"+r["images"][c]["digest"]
    with a.output.open("x") as f:
        for k,v in fields.items(): f.write(f"{k}={v}\n")
    print("Created non-secret release.env; do not use simulation references for deployment")
except (ValueError,OSError) as e: p.exit(2,f"DENIED: {e}\n")
