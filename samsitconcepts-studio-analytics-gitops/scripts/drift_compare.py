#!/usr/bin/env python3
"""Offline, read-only comparison of selected desired/live Deployment fields.
Not Argo status, admission validation, or server-side diff."""
import argparse,json
from pathlib import Path
import yaml
from release_contract import require
from validate_render import ns,NAMES
def compare(desired,live,env,role):
    require(env in ("dev","qa","prod") and role in NAMES,"Invalid scope")
    name,namespace=NAMES[role],ns(env,role)
    require(live.get("kind")=="Deployment" and live.get("metadata",{}).get("name")==name and live["metadata"].get("namespace")==namespace,"Live snapshot outside expected Deployment")
    matches=[d for d in yaml.safe_load_all(desired) if d and d.get("kind")=="Deployment" and d["metadata"]["name"]==name and d["metadata"]["namespace"]==namespace]
    require(len(matches)==1,"One desired Deployment required")
    d=matches[0]
    def fields(x):
        return {"release-version":x["metadata"].get("annotations",{}).get("studio-analytics/release-version"),"images":[c["image"] for c in x["spec"]["template"]["spec"]["containers"]],"serviceAccount":x["spec"]["template"]["spec"]["serviceAccountName"]}
    a,b=fields(d),fields(live)
    return {"scope":f"{namespace}/{name}","comparison":"DRIFT" if a!=b else "MATCH","differences":{k:{"desired":a[k],"live":b[k]} for k in a if a[k]!=b[k]},"note":"Selected fields only; replicas ignored because HPA owns them. Not actual Argo sync/health status."}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--desired",type=Path,required=True);p.add_argument("--live",type=Path,required=True);p.add_argument("--env",required=True,choices=("dev","qa","prod"));p.add_argument("--role",required=True,choices=("ui","api"));a=p.parse_args()
    try:print(json.dumps(compare(a.desired.read_text(),json.loads(a.live.read_text()),a.env,a.role),indent=2))
    except (ValueError,OSError,KeyError,TypeError) as e:p.exit(2,f"BLOCKED: {e}\n")
