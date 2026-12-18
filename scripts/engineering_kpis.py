#!/usr/bin/env python3
"""Aggregate redacted, measured event CSVs over explicit UTC reporting window."""
import argparse,csv,datetime as dt,json,statistics
from pathlib import Path
def ts(v):
    t=dt.datetime.fromisoformat(v.replace("Z","+00:00"))
    if t.tzinfo is None:raise ValueError("Timezone required")
    return t.astimezone(dt.timezone.utc)
def duration(a,b):
    x=(ts(b)-ts(a)).total_seconds()/3600
    if x<0:raise ValueError("Negative duration")
    return x
def calculate(rows,start,end):
    a,b=ts(start),ts(end)
    if a>=b:raise ValueError("Invalid reporting window")
    ids=set(); deploy=[]; leads=[]; recover=[]; builds=[]; fixes=[]; failures=success=0
    for r in rows:
        ident=r["id"]
        if not ident or ident in ids:raise ValueError("Duplicate or blank event identity")
        ids.add(ident);t=ts(r["completed_at"])
        if not a<=t<b:continue
        k=r["type"]; o=r["outcome"]
        if k=="deployment":
            if o not in ("success","failed"):raise ValueError("Invalid deployment outcome")
            deploy.append(o)
            if o=="success":leads.append(duration(r["started_at"],r["completed_at"]))
        elif k=="recovery":
            if o!="restored":raise ValueError("Recovery must be verified")
            recover.append(duration(r["started_at"],r["completed_at"]))
        elif k=="pipeline":
            if o not in ("success","failed"):raise ValueError("Invalid pipeline outcome")
            builds.append(duration(r["started_at"],r["completed_at"]))
            success+=o=="success";failures+=o=="failed"
        elif k=="vulnerability":
            if o!="verified_fixed":raise ValueError("Remediation must be verified")
            fixes.append(duration(r["started_at"],r["completed_at"]))
        else:raise ValueError("Unknown event type")
    avg=lambda xs:round(statistics.mean(xs),4) if xs else None
    # Empty dataset is unknown, not measured zero; coverage/completeness confirmed by owner.
    return {"window_start":start,"window_end_exclusive":end,"event_count":len(ids),
            "deployment_frequency_per_day":round(len(deploy)/((b-a).total_seconds()/86400),4) if deploy else None,
            "change_lead_time_hours_mean":avg(leads),"change_failure_rate":deploy.count("failed")/len(deploy) if deploy else None,
            "failed_deployment_recovery_hours_mean":avg(recover),
            "pipeline_success_rate":success/(success+failures) if success+failures else None,
            "pipeline_duration_hours_mean":avg(builds),"vulnerability_remediation_hours_mean":avg(fixes)}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("events",type=Path);p.add_argument("--start",required=True);p.add_argument("--end",required=True);a=p.parse_args()
    with a.events.open() as f:print(json.dumps(calculate(list(csv.DictReader(f)),a.start,a.end),indent=2))
