"""Opt-in, bounded EMF stdout telemetry. No network, secrets or customer data."""

import json
import os
import re
import time

ROUTES = {"/dashboard", "/version", "/health/ready", "/health/live", "/health/startup", "/integrations/aurora"}
DEPENDENCIES = {"aurora", "s3", "bedrock", "databricks-sql", "databricks-ai"}


def emit(kind, operation, status, elapsed, traceparent="", env=None):
    env = os.environ if env is None else env
    if env.get("M10_TELEMETRY") != "true" or env.get("M10_ENV") not in ("dev", "qa", "prod", "local"):
        return
    try:
        if kind not in ("request", "integration"):
            return
        valid = ROUTES if kind == "request" else DEPENDENCIES
        operation = operation if operation in valid else "other"
        service = "backend"
        dimension = ["Environment", "Service"] if kind == "request" else ["Environment", "Service", "Dependency"]
        fields = {
            "Environment": env["M10_ENV"],
            "Service": service,
            "event": kind,
            "operation": operation,
            "outcome": status if status in ("2xx", "3xx", "4xx", "5xx", "ok", "error") else "unknown",
        }
        if kind == "integration":
            fields["Dependency"] = operation
        prefix = "Request" if kind == "request" else "Integration"
        metrics = {
            prefix + "Count": 1,
            prefix + "Errors": int(status in ("5xx", "error")),
            prefix + "LatencyMs": max(0, min(300000, round(elapsed * 1000, 2))),
        }
        fields.update(metrics)
        fields["_aws"] = {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [
                {
                    "Namespace": "StudioAnalytics",
                    "Dimensions": [dimension],
                    "Metrics": [{"Name": k, "Unit": "Milliseconds" if k.endswith("Ms") else "Count"} for k in metrics],
                }
            ],
        }
        for key, regex in {
            "GIT_COMMIT": r"[0-9a-f]{40}",
            "BUILD_NUMBER": r"[0-9]{1,12}",
            "APP_VERSION": r"v?[0-9]+\.[0-9]+\.[0-9]+",
            "M10_IMAGE_DIGEST": r"sha256:[0-9a-f]{64}",
        }.items():
            value = env.get(key, "")
            if re.fullmatch(regex, value):
                fields[key] = value
        if (
            re.fullmatch(r"00-[0-9a-f]{32}-[0-9a-f]{16}-0[01]", traceparent)
            and traceparent[3:35] != "0" * 32
            and traceparent[36:52] != "0" * 16
        ):
            fields["trace_id"] = traceparent[3:35]
        print(json.dumps(fields, separators=(",", ":")), flush=True)
    except Exception:
        # Instrumentation must never alter business behavior.
        pass
