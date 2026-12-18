#!/usr/bin/env python3
"""Redacted saved-plan check for dedicated observability root only. No apply."""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
ALLOWED={"aws_cloudwatch_log_group.application","aws_sns_topic.alerts","aws_cloudwatch_metric_alarm.target_health",
         "aws_cloudwatch_metric_alarm.request_errors[\"frontend\"]","aws_cloudwatch_metric_alarm.request_errors[\"backend\"]",
         "aws_cloudwatch_metric_alarm.latency[\"frontend\"]","aws_cloudwatch_metric_alarm.latency[\"backend\"]",
         "aws_cloudwatch_dashboard.studio"}
def demand(ok,reason):
    if not ok:raise ValueError(reason)
def inspect(plan,prefix):
    demand(re.fullmatch(r"studio-analytics-[a-z0-9-]{2,30}",prefix) is not None,"Invalid reviewed prefix")
    demand(plan.get("format_version","").startswith("1." ) and plan.get("errored") is False and plan.get("complete") is True,"Incomplete or unsupported plan")
    demand(not plan.get("resource_drift"),"Drift must be assessed first")
    demand(not plan.get("deferred_changes"),"Deferred changes prohibited")
    items=[]
    for r in plan.get("resource_changes",[]):
        a=r.get("address");ch=r.get("change",{});actions=ch.get("actions")
        demand(a in ALLOWED and r.get("mode")=="managed" and r.get("provider_name")=="registry.terraform.io/hashicorp/aws","Resource outside observability scope")
        demand(actions in (["no-op"],["create"],["update"]),"Delete, replace, import or other action blocked")
        demand(not ch.get("importing"),"Import blocked")
        for v in ("before","after"):
            obj=ch.get(v)
            if obj is not None:
                name=obj.get("name") or obj.get("alarm_name") or obj.get("dashboard_name") or ""
                demand(name.startswith(prefix+"-") or name=="/studio-analytics/"+prefix+"/application","Unexpected resource name")
        items.append({"address":a,"action":actions[0]})
    demand(isinstance(plan.get("resource_changes"),list),"Plan resources missing")
    return sorted(items,key=lambda x:x["address"])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("plan",type=Path);p.add_argument("--prefix",required=True);p.add_argument("--commit",required=True);p.add_argument("--expected-sha256");a=p.parse_args()
    try:
        demand(re.fullmatch("[a-f0-9]{40}",a.commit),"Expected exact reviewed Git SHA")
        actual=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
        demand(actual==a.commit and not subprocess.check_output(["git","status","--porcelain"],text=True).strip(),"Require clean reviewed Git checkout")
        demand(a.plan.is_file() and not a.plan.is_symlink() and a.plan.stat().st_mode & 0o077==0,"Saved plan must be private regular file (chmod 600)")
        checksum=hashlib.sha256(a.plan.read_bytes()).hexdigest()
        demand(not a.expected_sha256 or checksum==a.expected_sha256,"Approved plan hash mismatch")
        raw=subprocess.check_output(["terraform","show","-json",str(a.plan.resolve())],stderr=subprocess.DEVNULL)
        result=inspect(json.loads(raw),a.prefix)
        print(json.dumps({"commit":a.commit,"plan_sha256":checksum,"changes":result,"state":"REVIEW_REQUIRED; not authorization"},indent=2))
    except (ValueError,OSError,subprocess.SubprocessError,TypeError,KeyError):
        p.exit(2,"BLOCKED: plan or checkout failed scope, custody or safety policy; review privately\n")
if __name__=="__main__":main()
