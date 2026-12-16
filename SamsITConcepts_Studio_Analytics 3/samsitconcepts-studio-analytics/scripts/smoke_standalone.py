#!/usr/bin/env python3
"""Host runtime smoke (not Docker). Starts only disposable loopback UI/API processes."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

ROOT=Path(__file__).resolve().parents[1]


def get(port,path,code=200):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}",timeout=5) as r:
            status,body=r.status,r.read().decode()
    except urllib.error.HTTPError as e:status,body=e.code,e.read().decode()
    if status!=code:raise RuntimeError(f"{path}: expected {code}, got {status}")
    return body


def wait(port,path,proc):
    for _ in range(40):
        if proc.poll() is not None:raise RuntimeError(f"Process exited {proc.returncode}")
        try:return get(port,path)
        except (OSError,RuntimeError):time.sleep(0.5)
    raise RuntimeError(f"Timed out waiting for {path}")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--python",default="python3")
    p.add_argument("--node",default="node")
    p.add_argument("--ui-port",type=int,default=13000)
    p.add_argument("--api-port",type=int,default=18000)
    a=p.parse_args()
    if not (1024<=a.ui_port<=65535 and 1024<=a.api_port<=65535 and a.ui_port!=a.api_port):
        p.error("Use two different unprivileged local ports")
    # Explicitly clear proxy configuration for this loopback-only exercise.
    env={k:v for k,v in os.environ.items() if k.lower() not in {"http_proxy","https_proxy","all_proxy","no_proxy"}}
    env["NO_PROXY"]="127.0.0.1,localhost"
    env.update(APP_PROFILE="local-demo",APP_VERSION="0.1.0",GIT_COMMIT="local-smoke",BUILD_NUMBER="host")
    with tempfile.TemporaryDirectory(prefix="sia-host-smoke-") as tmp:
        d=Path(tmp);f=ROOT/"frontend"
        shutil.copytree(f/".next/standalone",d/"ui")
        shutil.copytree(f/".next/static",d/"ui/.next/static",dirs_exist_ok=True)
        shutil.copytree(f/"public",d/"ui/public",dirs_exist_ok=True)
        def launch_api():
            return subprocess.Popen([a.python,"-m","uvicorn","app.main:app","--host","127.0.0.1","--port",str(a.api_port)],
                                    cwd=ROOT/"backend",env=env,stdout=log,stderr=subprocess.STDOUT)
        procs=[]
        def check(ok,message):
            if not ok:raise RuntimeError(message)
            print("PASS:",message,flush=True)
        with (d/"server.log").open("w") as log:
            try:
                api=launch_api();procs.append(api)
                ui=subprocess.Popen([a.node,"server.js"],cwd=d/"ui",
                                    env={**env,"HOSTNAME":"127.0.0.1","PORT":str(a.ui_port),"INTERNAL_API_URL":f"http://127.0.0.1:{a.api_port}"},
                                    stdout=log,stderr=subprocess.STDOUT);procs.append(ui)
                wait(a.api_port,"/health/ready",api);wait(a.ui_port,"/health/ready",ui)
                for part in ("live","startup","ready"):
                    check(bool(json.loads(get(a.api_port,"/health/"+part))),"API probe "+part)
                    check(bool(json.loads(get(a.ui_port,"/health/"+part))),"UI probe "+part)
                check(json.loads(get(a.ui_port,"/health/dependencies"))["status"]=="ready","UI server-side dependency")
                check("773.00" in get(a.ui_port,"/") and "API connected" in get(a.ui_port,"/"),"original dashboard")
                for port in (a.ui_port,a.api_port):
                    check(json.loads(get(port,"/version"))["git_commit"]=="local-smoke","runtime metadata")
                api.terminate();api.wait(timeout=10)
                check(json.loads(get(a.ui_port,"/health/dependencies",503))["status"]=="degraded","dependency outage")
                check("API unavailable" in get(a.ui_port,"/"),"UI graceful degradation")
                check(json.loads(get(a.ui_port,"/health/ready"))["status"]=="ready","UI remains ready")
                api=launch_api();procs.append(api);wait(a.api_port,"/health/ready",api)
                check("API connected" in get(a.ui_port,"/"),"API recovery")
            finally:
                for child in procs:
                    if child.poll() is None:
                        child.terminate()
                        try:child.wait(timeout=10)
                        except subprocess.TimeoutExpired:child.kill();child.wait()
    print("Host standalone smoke complete; not Docker or AWS deployment.")


if __name__=="__main__":main()
