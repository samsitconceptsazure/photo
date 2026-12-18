#!/usr/bin/env python3
"""Non-destructive DEV smoke after an operator establishes a loopback port-forward.
Real signed ECR digests are not proven by HTTP; separately inspect pod imageID.
"""
import argparse,json,urllib.request
from pathlib import Path
from gitops_release import read_lock,require
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def smoke(port,record,opener=None):
    require(type(port) is int and 1024<=port<=65535,"Unprivileged loopback port required")
    base=f"http://127.0.0.1:{port}"
    op=opener or urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def get(path):
        with op.open(base+path,timeout=5) as resp:
            require(resp.status==200,f"{path} unhealthy")
            return resp.read(256*1024)
    for path in ("/health/startup","/health/live","/health/ready"):
        require(json.loads(get(path))["status"] in ("ok","ready"),f"Unhealthy {path}")
    dependencies=json.loads(get("/health/dependencies"));require(dependencies.get("status")=="ready" and dependencies.get("api")=="ready","Backend forwarding failed")
    v=json.loads(get("/version"))
    require(v.get("git_commit")==record["source_commit"] and v.get("version")==record["version"][1:] and str(v.get("build_number"))==str(record["build_number"]),"Frontend runtime version differs from release lock")
    html=get("/").decode("utf-8")
    require("API connected" in html and "SYN-1001" in html and "API unavailable" not in html,"Dashboard did not render synthetic backend data")
    return {"status":"PASS","scope":"DEV localhost HTTP only","version":v["version"],"backend":"ready via Next.js server forwarding","imageID":"verify separately with kubectl"}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument("--port",type=int,default=13000);a=p.parse_args()
    try:
        lock=read_lock(a.repo,"dev");r=lock["release"]
        require(r and r["artifact_mode"]=="registry-reference","DEV real release lock required for live smoke")
        print(json.dumps(smoke(a.port,r),indent=2))
    except (ValueError,OSError,KeyError,TypeError) as e:p.exit(2,f"BLOCKED: {e}\n")
