#!/usr/bin/env python3
"""Validate Application/AppProject documents against local official Argo CRD schemas.
Not a substitute for server-side dry run or controller behavior."""
import argparse
from pathlib import Path
import yaml
from jsonschema import Draft7Validator

def schema(path,kind):
    data=yaml.safe_load(path.read_text())
    assert data["spec"]["group"]=="argoproj.io" and data["spec"]["names"]["kind"]==kind
    return next(v["schema"]["openAPIV3Schema"] for v in data["spec"]["versions"] if v["name"]=="v1alpha1")
def verify(paths,application,project):
    schemas={"Application":schema(application,"Application"),"AppProject":schema(project,"AppProject")}
    count=0
    for path in paths:
        for doc in yaml.safe_load_all(path.read_text()):
            if not doc:continue
            if doc.get("apiVersion")!="argoproj.io/v1alpha1" or doc.get("kind") not in schemas:raise ValueError("Unexpected resource for Argo schema validation")
            Draft7Validator(schemas[doc["kind"]]).validate(doc)
            count+=1
    return count
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--application-crd",required=True,type=Path);p.add_argument("--project-crd",required=True,type=Path);p.add_argument("manifests",nargs="+",type=Path);a=p.parse_args()
    print(f"Validated {verify(a.manifests,a.application_crd,a.project_crd)} Argo custom resources against reference CRD schema")
