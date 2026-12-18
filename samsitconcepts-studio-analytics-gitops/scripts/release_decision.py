#!/usr/bin/env python3
"""Evaluate redacted operator-reviewed edge/monitoring observations; no control-plane writes."""
import argparse
import json
import math
from pathlib import Path
from datetime import datetime, timezone, timedelta
from release_assurance import stamp
from release_contract import require


def number(x):
    return type(x) in (int,float) and math.isfinite(x) and x >= 0


def evaluate(snapshot, review, thresholds):
    require(snapshot["release_decision"] == "PENDING_ALB_TLS_SSO_INTEGRATIONS_MONITORING_REVIEW"
            and snapshot["argo"]["sync"] == "Synced" and snapshot["argo"]["health"] == "Healthy"
            and snapshot["smoke"]["http"] == "PASS", "Missing deployment evidence")
    require(snapshot["smoke"]["profile"] == "aws-secure", "Local-demo cannot confirm secure release")
    require(set(review) == {"scope","environment","lock_sha256","revision","start","end","target_health",
            "checks","request_count","target_5xx","elb_5xx","max_minute_p95_ms","reference"}, "Invalid review fields")
    require(review["scope"] == "live-training-sandbox" and review["environment"] == snapshot["environment"] and
            review["lock_sha256"] == snapshot["lock_sha256"] and review["revision"] == snapshot["argo"]["revision"], "Wrong release/scope")
    require(isinstance(review["reference"],str) and review["reference"].strip(), "Independent review reference required")
    require(set(thresholds) == {"window_minutes","min_requests","max_target_5xx_ratio","max_elb_5xx","max_minute_p95_ms"}
            and all(number(v) for v in thresholds.values()), "Explicit finite approved thresholds required")
    require(1 <= thresholds["window_minutes"] <= 120 and thresholds["min_requests"] >= 1 and
            thresholds["max_target_5xx_ratio"] <= 1 and thresholds["max_minute_p95_ms"] > 0, "Invalid thresholds")
    start,end=stamp(review["start"]),stamp(review["end"])
    require(stamp(snapshot["observed_at"]) <= start < end <= datetime.now(timezone.utc), "Monitoring window must follow observation and not be in future")
    require(end-start >= timedelta(minutes=thresholds["window_minutes"]), "Insufficient observation window")
    h = review["target_health"]
    require(isinstance(h,list) and h and all(v == "healthy" for v in h), "Unhealthy, missing or draining ALB target")
    checks = review["checks"]
    require(isinstance(checks,dict) and set(checks) == {"target_mapping","https","google_oidc","critical_read_only_integrations","waf","private_backend","cloudwatch_data_complete"} and
            all(v == "PASS" for v in checks.values()), "External validation missing or failed")
    n,err,elb,p95 = (review[k] for k in ("request_count","target_5xx","elb_5xx","max_minute_p95_ms"))
    require(all(number(v) for v in (n,err,elb,p95)) and all(type(v) is int for v in (n,err,elb)), "Metric missing/invalid")
    require(n >= thresholds["min_requests"] and err <= n, "Insufficient or invalid sample count")
    require(err/n <= thresholds["max_target_5xx_ratio"] and elb <= thresholds["max_elb_5xx"]
            and p95 <= thresholds["max_minute_p95_ms"], "Release metric threshold exceeded")
    return {"decision":"HEALTHY_CANDIDATE","target_5xx_ratio":err/n,"requests":n,
            "scope":"reviewed observation, requires Release Manager confirmation; not automatic deploy or closure"}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("snapshot","review","thresholds"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    try:
        print(json.dumps(evaluate(*[json.loads(getattr(a,k).read_text()) for k in ("snapshot","review","thresholds")]),indent=2))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        p.exit(2,"RECOVERY REQUIRED / NOT CONFIRMED: "+(str(exc) if isinstance(exc,ValueError) else type(exc).__name__)[:200]+"\n")
