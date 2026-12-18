#!/usr/bin/env python3
"""M09 read-only release observation. No kubectl apply, Argo sync or AWS mutations."""
import argparse
from datetime import datetime, timezone
import json
import re
import subprocess
from pathlib import Path
import urllib.request
import urllib.error

from gitops_release import read_lock, require
from release_contract import SHA, matches
from validate_render import ns
from release_assurance import digest


def owned(obj, uid, kind):
    return any(ref.get("uid") == uid and ref.get("kind") == kind and ref.get("controller") is True
               for ref in obj["metadata"].get("ownerReferences", []))


def image_match(image_id, expected):
    # Fail closed for config IDs or multi-platform index/manifest mismatches.
    return isinstance(image_id, str) and image_id.removeprefix("docker-pullable://").removeprefix("containerd://") == expected


def component(env, role, record, deploy, replicasets, pods, service, ingress):
    name = "studio-analytics-" + role
    namespace = ns(env, role)
    image = record["images"]["frontend" if role == "ui" else "backend"]
    expected = image["repository"] + "@" + image["digest"]
    meta, spec, status = deploy["metadata"], deploy["spec"], deploy["status"]
    require(meta["name"] == name and meta["namespace"] == namespace, "Unexpected workload")
    annotations = meta.get("annotations", {})
    require(annotations.get("studio-analytics/source-commit") == record["source_commit"]
            and annotations.get("studio-analytics/release-version") == record["version"]
            and annotations.get("studio-analytics/build-number") == str(record["build_number"]), "Deployment provenance mismatch")
    require(status.get("observedGeneration") == meta["generation"], "Deployment controller has not observed generation")
    count = spec.get("replicas", 1)
    require(type(count) is int and count >= (1 if env == "dev" else 2), "Insufficient desired replica count")
    require(all(status.get(k) == count for k in ("replicas","updatedReplicas","availableReplicas","readyReplicas"))
            and status.get("unavailableReplicas", 0) == 0, "Rollout not fully available or old replicas remain")
    require(spec["strategy"] == {"type":"RollingUpdate","rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}, "Rolling policy changed")
    containers = spec["template"]["spec"]["containers"]
    require(len(containers) == 1 and containers[0]["image"] == expected, "Deployment image mismatch")
    rs_uids = {r["metadata"]["uid"] for r in replicasets if owned(r, meta["uid"], "Deployment")}
    require(rs_uids, "No owned ReplicaSets")
    active = [p for p in pods if p["metadata"]["namespace"] == namespace and
              p["metadata"].get("labels", {}).get("app.kubernetes.io/name") == name]
    require(len(active) == count, "Unexpected number of selected pods")
    for pod in active:
        m, s = pod["metadata"], pod["status"]
        require(not m.get("deletionTimestamp") and any(owned(pod, uid, "ReplicaSet") for uid in rs_uids), "Selected pod not current owned workload")
        require(s.get("phase") == "Running" and any(c.get("type") == "Ready" and c.get("status") == "True" for c in s.get("conditions", [])), "Pod unhealthy")
        c = s.get("containerStatuses", [])
        require(len(c) == 1 and c[0]["name"] == containers[0]["name"] and c[0]["ready"] is True and
                image_match(c[0].get("imageID"), expected), "Running image digest/ready mismatch")
    ss = service["spec"]
    require(service["metadata"]["name"] == name and service["metadata"]["namespace"] == namespace and
            ss.get("selector") == {"app.kubernetes.io/name": name} and ss.get("type") == "ClusterIP" and
            not ss.get("externalIPs") and not ss.get("externalName"), "Unexpected service exposure")
    if role == "api":
        # Reject any ingress in the private API namespace, even unrelated.
        require(not ingress, "Ingress exists in private backend namespace; require owner review")
    return {"role":role,"replicas":count,"image":expected,"rollout":"complete","private_service":True}


def argo_status(app, env, revision):
    require(matches(SHA, revision) and app["metadata"]["name"] == "studio-analytics-" + env, "Wrong app or revision")
    st = app["status"]
    require(st["sync"]["status"] == "Synced" and st["sync"]["revision"] == revision and
            st["health"]["status"] == "Healthy", "Argo not synced/healthy at approved revision")
    op = st["operationState"]
    require(op["phase"] == "Succeeded" and op["syncResult"]["revision"] == revision, "Full sync operation did not succeed")
    require(not op["operation"]["sync"].get("resources") and "ApplyOutOfSyncOnly=true" not in op["operation"]["sync"].get("syncOptions", []), "Selective sync bypasses hooks")
    return {"revision":revision,"sync":"Synced","health":"Healthy","operation":"Succeeded"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def smoke_http(ui_port, api_port, record, profile, opener=None):
    require(profile in ("local-demo","aws-secure") and type(ui_port) is int and type(api_port) is int
            and 1024 <= ui_port <= 65535 and 1024 <= api_port <= 65535 and ui_port != api_port, "Invalid loopback ports/profile")
    op = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    def get(port, path):
        with op.open(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
            require(r.status == 200, "HTTP smoke failed")
            return r.read(262144)
    for port in (ui_port, api_port):
        for endpoint, value in (("startup","ok"),("live","ok"),("ready","ready")):
            require(json.loads(get(port, "/health/" + endpoint))["status"] == value, "Probe failed")
        v = json.loads(get(port, "/version"))
        require(v["version"] == record["version"][1:] and v["git_commit"] == record["source_commit"]
                and str(v["build_number"]) == str(record["build_number"]), "HTTP version mismatch")
    require(json.loads(get(api_port,"/health/ready")).get("profile") == profile, "Runtime application profile mismatch")
    d = json.loads(get(ui_port,"/health/dependencies"))
    require(d.get("status") == "ready" and d.get("api") == "ready", "Private API dependency failed")
    html = get(ui_port, "/").decode()
    if profile == "aws-secure":
        require("Access restricted" in html and "SYN-1001" not in html, "Unauthenticated content leaked")
        try:
            get(ui_port, "/api/dashboard")
        except urllib.error.HTTPError as e:
            require(e.code == 401, "Expected unauthenticated rejection")
        else:
            raise ValueError("Unauthorized dashboard access")
    else:
        require("API connected" in html and "SYN-1001" in html and "API unavailable" not in html, "Synthetic dashboard failed")
    return {"http":"PASS","profile":profile,"scope":"loopback only; does not prove public TLS/ALB/SSO/integrations"}


def kubectl(context, namespace, *args):
    cmd = ["kubectl","--context",context,"--namespace",namespace,"--request-timeout=15s",*args,"-o","json"]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=25, check=True)
    return json.loads(result.stdout)


def observe(repo, env, context, revision, ui_port, api_port, profile):
    require(matches(SHA, revision) and context and not context.startswith("-"), "Explicit sandbox context and revision required")
    lock = read_lock(repo,env,revision)
    require(lock["release"] and lock["release"]["artifact_mode"] == "registry-reference", "Actual registry record required")
    record = lock["release"]
    a = argo_status(kubectl(context,"argocd","get","application","studio-analytics-"+env),env,revision)
    results=[]
    for role in ("api","ui"):
        n = ns(env,role)
        name="studio-analytics-"+role
        sel="app.kubernetes.io/name="+name
        results.append(component(env,role,record,kubectl(context,n,"get","deployment",name),
            kubectl(context,n,"get","replicaset","-l",sel)["items"],
            kubectl(context,n,"get","pod","-l",sel)["items"],
            kubectl(context,n,"get","service",name),
            kubectl(context,n,"get","ingress")["items"]))
    smoke = smoke_http(ui_port,api_port,record,profile)
    return {"scope":"operator read-only observation; verify sandbox/context independently","environment":env,
            "observed_at":datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "lock_sha256":digest(lock),
            "argo":a, "components":results,"smoke":smoke,
            "release_decision":"PENDING_ALB_TLS_SSO_INTEGRATIONS_MONITORING_REVIEW"}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path("."))
    p.add_argument("--env",choices=("dev","qa","prod"),required=True)
    p.add_argument("--context",required=True)
    p.add_argument("--revision",required=True)
    p.add_argument("--ui-port",type=int,default=13000)
    p.add_argument("--api-port",type=int,default=18000)
    p.add_argument("--profile",choices=("local-demo","aws-secure"),required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--confirm-dedicated-sandbox",action="store_true",required=True)
    a=p.parse_args()
    try:
        report=observe(a.repo,a.env,a.context,a.revision,a.ui_port,a.api_port,a.profile)
        with a.out.open("x") as f:json.dump(report,f,indent=2)
        print("Read-only checks passed; release decision remains PENDING")
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        p.exit(2,"RECOVERY ASSESSMENT: "+(str(exc) if isinstance(exc,ValueError) else type(exc).__name__)[:200]+"\n")
