#!/usr/bin/env python3
"""Verify the already-built UI/API images in a disposable local Compose project."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]


def run(args, env=None, cwd=ROOT):
    r = subprocess.run(args, env=env, cwd=cwd, text=True, capture_output=True)
    if r.returncode:
        raise RuntimeError(f"Command failed ({args[0]} {args[1]}): {r.stderr[-2000:]}")
    return r.stdout.strip()


def http(port, path, status=200):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
            code, content = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        code, content = e.code, e.read().decode()
    if code != status:
        raise RuntimeError(f"{path}: expected {status}; got {code}")
    return content


def smoke(compose_file, ui_image, api_image, port, expected=None):
    if not 1024 <= port <= 65535:
        raise ValueError("Use an unprivileged loopback port")
    project = "sia-m03-" + uuid.uuid4().hex[:10]
    env = {**os.environ, "UI_IMAGE": ui_image, "API_IMAGE": api_image, "UI_PORT": str(port)}
    cmd = ["docker", "compose", "-f", str(compose_file), "-p", project]
    checks = []
    def compose(*args):
        return run([*cmd, *args], env, compose_file.parent)
    def check(ok, label):
        if not ok:
            raise RuntimeError(label)
        checks.append(label)
    try:
        compose("up", "--no-build", "--pull", "never", "--wait", "--wait-timeout", "150")
        for service, uid in (("ui", "1000"), ("api", "10001")):
            cid = compose("ps", "-q", service)
            obj = json.loads(run(["docker", "inspect", cid], env))[0]
            check(obj["State"]["Health"]["Status"] == "healthy", f"{service} healthy")
            check(obj["Config"]["User"].split(":")[0] == uid, f"{service} configured non-root")
            check(obj["HostConfig"]["ReadonlyRootfs"] is True, f"{service} read-only filesystem")
            check("ALL" in obj["HostConfig"]["CapDrop"], f"{service} capabilities dropped")
            if service == "api":
                check(not obj["HostConfig"].get("PortBindings"), "API has no published port")
                # Verify actual running UID and API readiness from its own isolated network.
                check(compose("exec", "-T", "api", "python", "-c", "import os; print(os.getuid())") == uid,
                      "API actual non-root UID")
            else:
                check(compose("exec", "-T", "ui", "node", "-e", "console.log(process.getuid())") == uid,
                      "UI actual non-root UID")
                ports = obj["HostConfig"].get("PortBindings", {}).get("3000/tcp", [])
                check(len(ports) == 1 and ports[0]["HostIp"] == "127.0.0.1", "UI loopback-only port")
        for path in ("/health", "/health/live", "/health/startup", "/health/ready", "/health/dependencies"):
            check(bool(json.loads(http(port, path))), f"UI {path} passes")
        page = http(port, "/")
        check("API connected" in page and "$773.00" in page, "Original dashboard and internal service DNS")
        if expected:
            for service in ("ui","api"):
                if service=="ui":
                    version=json.loads(http(port,"/version"))
                else:
                    version=json.loads(compose("exec","-T","api","python","-c",
                        "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/version').read().decode())"))
                check(all(version[k]==v for k,v in expected.items()), f"{service} runtime release metadata matches")
        # Stop only disposable API; no production traffic. UI liveness remains local.
        compose("stop", "api")
        check(json.loads(http(port, "/health/ready"))["status"] == "ready", "UI remains ready")
        check(json.loads(http(port, "/health/dependencies", 503))["status"] == "degraded", "Dependency outage detected")
        check("API unavailable" in http(port, "/"), "Dashboard degrades gracefully")
        compose("start", "api")
        deadline=time.monotonic()+45
        while True:
            try:
                if json.loads(http(port,"/health/dependencies"))["status"] == "ready":
                    break
            except (RuntimeError, OSError):
                if time.monotonic() >= deadline:
                    raise RuntimeError("API did not recover")
            if time.monotonic() >= deadline:
                raise RuntimeError("API did not recover")
            time.sleep(2)
        check("API connected" in http(port,"/"), "Dashboard recovers")
        return checks
    finally:
        try:
            compose("down", "--remove-orphans")
        except RuntimeError:
            raise RuntimeError(f"Cleanup failed; inspect only disposable Compose project {project}")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ui-image",default="studio-analytics-frontend:local")
    p.add_argument("--api-image",default="studio-analytics-backend:local")
    p.add_argument("--port",type=int,default=13000)
    a=p.parse_args()
    try:
        print(json.dumps({"classification":"actual local container smoke", "checks":smoke(ROOT/"compose.yaml",a.ui_image,a.api_image,a.port)}, indent=2))
    except (RuntimeError,ValueError,OSError) as e:
        p.exit(2,f"FAIL: {e}\n")
if __name__=="__main__": main()
