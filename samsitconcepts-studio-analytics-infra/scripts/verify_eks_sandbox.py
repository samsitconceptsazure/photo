#!/usr/bin/env python3
"""Read-only DEV sandbox identity, endpoint, subnet and add-on preflight.
Does not provision, mutate Kubernetes, assert network-policy enforcement or apply.
"""
import argparse,json,re,subprocess,sys
from urllib.parse import urlparse

def require(ok,message):
    if not ok:raise ValueError(message)
def cli(*args):
    r=subprocess.run(args,capture_output=True,text=True,timeout=45)
    require(r.returncode==0,f"{args[0]} read-only query failed (exit {r.returncode}); inspect locally")
    return json.loads(r.stdout)
def scope(account,cluster,identity,detail,config):
    require(re.fullmatch(r"[0-9]{12}",account or "") and account!="000000000000","Approved sandbox account required")
    require(re.fullmatch(r"studio-analytics-[a-z0-9][a-z0-9-]{1,40}",cluster or ""),"Dedicated sandbox cluster name required")
    require(identity.get("Account")==account,"AWS caller account mismatch")
    require(detail.get("arn")==f"arn:aws:eks:us-east-1:{account}:cluster/{cluster}" and detail.get("status")=="ACTIVE","Wrong/inactive EKS cluster")
    require(detail.get("tags",{}).get("Project")=="studio-analytics" and detail["tags"].get("Environment")=="sandbox","Sandbox ownership tags missing; obtain owner approval")
    require(len(config.get("clusters",[]))==1 and len(config.get("contexts",[]))==1,"Minified kubeconfig expected")
    cfg=config["clusters"][0]["cluster"]
    require(not cfg.get("insecure-skip-tls-verify") and cfg.get("server")==detail.get("endpoint") and cfg.get("certificate-authority-data")==detail.get("certificateAuthority",{}).get("data") and bool(cfg.get("certificate-authority-data")),"Kubeconfig endpoint or CA does not match approved cluster")
    require(urlparse(cfg["server"]).scheme=="https","TLS endpoint required")
    vpc=detail["resourcesVpcConfig"]
    cidrs=vpc.get("publicAccessCidrs",[])
    require(not vpc.get("endpointPublicAccess") or (cidrs and not any(x in ("0.0.0.0/0","::/0") for x in cidrs)),"Unrestricted public API endpoint not accepted")
    return True
def namespace_ok(obj,role):
    m=obj.get("metadata",{}); labels=m.get("labels",{})
    return m.get("name")==f"{role}-dev" and labels.get("studio-analytics/environment")=="dev" and labels.get("studio-analytics/component")==role
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--profile",required=True);p.add_argument("--account",required=True);p.add_argument("--cluster",required=True);p.add_argument("--context",required=True);a=p.parse_args()
    try:
        AWS=["aws","--profile",a.profile,"--region","us-east-1","--no-cli-pager"]
        require(a.profile!="default","Use explicit named sandbox profile")
        identity=cli(*AWS,"sts","get-caller-identity","--output","json")
        detail=cli(*AWS,"eks","describe-cluster","--name",a.cluster,"--output","json")["cluster"]
        K=["kubectl","--context",a.context,"--request-timeout=20s"]
        config=cli(*K,"config","view","--minify","--raw","-o","json")
        require(config.get("current-context")==a.context,"Explicit kubeconfig context mismatch")
        scope(a.account,a.cluster,identity,detail,config)
        subs=detail["resourcesVpcConfig"]["subnetIds"]
        subnets=cli(*AWS,"ec2","describe-subnets","--subnet-ids",*subs,"--output","json")["Subnets"]
        require(len(subnets)==len(subs) and all(not s.get("MapPublicIpOnLaunch") for s in subnets),"Some cluster subnets auto-assign public IPv4; review routing/worker placement")
        nodes=cli(*K,"get","nodes","-o","json")["items"]
        linux_amd64=[n for n in nodes if n["metadata"]["labels"].get("kubernetes.io/os")=="linux" and n["metadata"]["labels"].get("kubernetes.io/arch")=="amd64" and not n.get("spec",{}).get("unschedulable") and any(c.get("type")=="Ready" and c.get("status")=="True" for c in n["status"]["conditions"])]
        require(linux_amd64,"No Ready schedulable Linux amd64 nodes")
        namespaces=cli(*K,"get","namespaces","-o","json")["items"]
        for role in ("ui","api"):
            found=[n for n in namespaces if n["metadata"]["name"]==f"{role}-dev"]
            require(not found or namespace_ok(found[0],role),"Existing DEV namespace ownership mismatch")
        dns=cli(*K,"-n","kube-system","get","pods","-l","k8s-app=kube-dns","-o","json")["items"]
        require(any(p["status"].get("phase")=="Running" for p in dns),"CoreDNS selector not validated")
        metrics=cli(*K,"get","--raw","/apis/metrics.k8s.io/v1beta1")
        require(metrics.get("groupVersion")=="metrics.k8s.io/v1beta1","Metrics API unavailable")
        print(json.dumps({"result":"Read-only preflight passed; not permission to deploy","cluster_scope":"explicit sandbox tags/account/context/CA checked",
          "cluster_version":detail["version"],"cluster_subnets_no_public_ip_autoassign":True,"ready_amd64_nodes":len(linux_amd64),
          "zone_count":len({n["metadata"]["labels"].get("topology.kubernetes.io/zone") for n in linux_amd64 if n["metadata"]["labels"].get("topology.kubernetes.io/zone")}),
          "metrics_api":"discovered","network_policy":"REQUIRES live positive/negative validation",
          "remaining":"review node subnet routes, SGs, CNI enforcement, DNS policy, IAM pull permissions, capacity and namespace ownership before DEV-only manual apply"},indent=2))
    except (ValueError,OSError,KeyError,TypeError,subprocess.TimeoutExpired) as e:p.exit(2,f"BLOCKED: {e}\n")
if __name__=="__main__":main()
