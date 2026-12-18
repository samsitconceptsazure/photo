#!/usr/bin/env python3
"""Read-only additional scope check for M06. Never installs Argo CD."""
import argparse,json
from verify_eks_sandbox import cli,scope,require
ENVS=("dev","qa","prod")
def check_namespaces(items,envs):
    require("dev" in envs and set(envs)<=set(ENVS) and ("prod" not in envs or "qa" in envs),"Invalid scope")
    approved={"argocd":{"studio-analytics/platform":"dedicated-argocd"}}
    for env in envs:
        for role in ("ui","api"):
            approved[role if env=="prod" else f"{role}-{env}"]={"studio-analytics/environment":env,"studio-analytics/component":role}
    for n in items:
        m=n["metadata"];name=m["name"]
        if name in approved:require(all(m.get("labels",{}).get(k)==v for k,v in approved[name].items()),f"Namespace {name} not labeled for this dedicated sandbox")
    return approved
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for x in ("profile","account","cluster","context"):p.add_argument("--"+x,required=True)
    p.add_argument("--environments",nargs="+",choices=ENVS,default=["dev"]);a=p.parse_args()
    try:
        require(a.profile!="default","Named sandbox profile required")
        AWS=["aws","--profile",a.profile,"--region","us-east-1","--no-cli-pager"]
        K=["kubectl","--context",a.context,"--request-timeout=20s"]
        identity=cli(*AWS,"sts","get-caller-identity","--output","json")
        cluster=cli(*AWS,"eks","describe-cluster","--name",a.cluster,"--output","json")["cluster"]
        config=cli(*K,"config","view","--minify","--raw","-o","json")
        require(config.get("current-context")==a.context,"Explicit context mismatch")
        scope(a.account,a.cluster,identity,cluster,config)
        items=cli(*K,"get","ns","-o","json")["items"]
        approved=check_namespaces(items,a.environments)
        if any(x["metadata"]["name"]=="argocd" for x in items):
            api=cli(*K,"get","--raw","/apis")
            if any(g["name"]=="argoproj.io" for g in api["groups"]):
                apps=cli(*K,"-n","argocd","get","applications.argoproj.io","-o","json")["items"]
                require(all(x["metadata"]["name"] in {f"studio-analytics-{e}" for e in a.environments} for x in apps),"Unrelated Argo Application exists; stop")
        print(json.dumps({"status":"Scope checks passed; not proof of ownership or install approval","namespace_scope":sorted(approved),"remaining":"Verify cluster dedication, workloads, all Argo resources, storage, RBAC, CNI and approved change with platform owner."},indent=2))
    except (ValueError,OSError,KeyError,TypeError) as e:p.exit(2,f"BLOCKED: {e}\n")
if __name__=="__main__":main()
