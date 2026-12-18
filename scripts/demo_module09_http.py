#!/usr/bin/env python3
"""Real host Next.js/FastAPI smoke for new verifier; synthetic loopback only."""
import argparse
import copy
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
A=ROOT/"samsitconcepts-studio-analytics"
G=ROOT/"samsitconcepts-studio-analytics-gitops"
sys.path.insert(0,str(G/"scripts"))
from deployment_verify import smoke_http
from render_overlay import fixture
sys.path.insert(0,str(A/"scripts"))
from smoke_standalone import wait

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--python",required=True);p.add_argument("--node",default="node")
    p.add_argument("--ui-port",type=int,default=13009);p.add_argument("--api-port",type=int,default=18009);a=p.parse_args()
    r=fixture()
    env={k:v for k,v in os.environ.items() if k.lower() not in ("http_proxy","https_proxy","all_proxy","no_proxy")}
    env.update(NO_PROXY="127.0.0.1,localhost",APP_PROFILE="local-demo",APP_VERSION=r["version"][1:],
               GIT_COMMIT=r["source_commit"],BUILD_NUMBER=str(r["build_number"]))
    with tempfile.TemporaryDirectory() as t:
        d=Path(t);f=A/"frontend"
        shutil.copytree(f/".next/standalone",d/"ui")
        shutil.copytree(f/".next/static",d/"ui/.next/static",dirs_exist_ok=True)
        shutil.copytree(f/"public",d/"ui/public",dirs_exist_ok=True)
        children=[]
        with (d/"log").open("w") as log:
            try:
                api=subprocess.Popen([a.python,"-m","uvicorn","app.main:app","--host","127.0.0.1","--port",str(a.api_port)],cwd=A/"backend",env=env,stdout=log,stderr=subprocess.STDOUT);children.append(api)
                ui=subprocess.Popen([a.node,"server.js"],cwd=d/"ui",env={**env,"HOSTNAME":"127.0.0.1","PORT":str(a.ui_port),"INTERNAL_API_URL":f"http://127.0.0.1:{a.api_port}"},stdout=log,stderr=subprocess.STDOUT);children.append(ui)
                wait(a.api_port,"/health/ready",api);wait(a.ui_port,"/health/ready",ui)
                print(smoke_http(a.ui_port,a.api_port,r,"local-demo"))
                bad=copy.deepcopy(r);bad["source_commit"]="f"*40
                try:smoke_http(a.ui_port,a.api_port,bad,"local-demo")
                except ValueError:print("PASS negative: version mismatch rejected")
                else:raise RuntimeError("Version mismatch accepted")
                api.terminate();api.wait(timeout=10)
                try:smoke_http(a.ui_port,a.api_port,r,"local-demo")
                except (ValueError,OSError):print("PASS negative: API outage rejected")
                else:raise RuntimeError("API outage accepted")
            finally:
                for child in children:
                    if child.poll() is None:
                        child.terminate()
                        try:child.wait(timeout=10)
                        except subprocess.TimeoutExpired:child.kill();child.wait()
    print("Real loopback HTTP smoke only; no EKS, SSO, AWS or actual ECR image executed.")
if __name__=="__main__":main()
