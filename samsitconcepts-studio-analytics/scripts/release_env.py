#!/usr/bin/env python3
"""Export a validated non-secret JSON record as simple release.env, not shell commands."""
import argparse
import json
from pathlib import Path

from release_contract import COMPONENTS, validate


def render(record):
    r=validate(record)
    fields={"APP_VERSION":r["version"][1:],"GIT_COMMIT":r["source_commit"],"BUILD_NUMBER":r["build_number"],
            "JIRA_ISSUE":r["issue"],"PULL_REQUEST":r["pull_request"],"ARTIFACT_MODE":r["artifact_mode"]}
    for c in COMPONENTS:
        fields[c.upper()+"_IMAGE"]=r["images"][c]["repository"]+"@"+r["images"][c]["digest"]
    return "".join(f"{k}={v}\n" for k,v in fields.items())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("record",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        data=render(json.loads(a.record.read_text()))
        with a.output.open("x") as f:f.write(data)
        print("Created non-secret release.env; do not use simulation references for deployment")
    except (ValueError,OSError) as e:p.exit(2,f"DENIED: {e}\n")


if __name__=="__main__":main()
