#!/usr/bin/env python3
"""Verify rendered Kubernetes objects against the expected environment and lock.
PyYAML is required on the approved validation runner. This is not admission control.
"""
import argparse,json,re
from pathlib import Path
import yaml
from release_contract import require
ALLOWED={"Namespace","ConfigMap","ServiceAccount","Service","Deployment","HorizontalPodAutoscaler","PodDisruptionBudget","NetworkPolicy"}
NAMES={"ui":"studio-analytics-ui","api":"studio-analytics-api"}
def ns(env,role):return role if env=="prod" else f"{role}-{env}"
def validate_manifest(raw,env,record,mode="preview"):
    docs=[d for d in yaml.safe_load_all(raw) if d is not None]
    require(env in ("dev","qa","prod") and docs,"Empty or invalid target")
    require(all(isinstance(d,dict) and d.get("kind") in ALLOWED for d in docs),"Unexpected resource kind (no Ingress, Secret, RBAC, or cloud controller object)")
    names={ns(env,"ui"),ns(env,"api")}; keys=set(); indexed={}
    for d in docs:
        meta=d.get("metadata",{});kind=d["kind"];name=meta.get("name");namespace=meta.get("namespace")
        require(isinstance(name,str) and name,"Missing resource name")
        require((kind=="Namespace" and name in names and not namespace) or (kind!="Namespace" and namespace in names),"Resource crosses environment namespace boundary")
        key=(kind,namespace,name);require(key not in keys,"Duplicate object");keys.add(key);indexed[key]=d
        require(meta.get("annotations",{}).get("studio-analytics/render-mode")==mode,"Render classification missing")
        require(meta["annotations"].get("studio-analytics/source-commit")==record["source_commit"] and meta["annotations"].get("studio-analytics/release-version")==record["version"] and meta["annotations"].get("studio-analytics/build-number")==str(record["build_number"]) and meta["annotations"].get("studio-analytics/artifact-mode")==record["artifact_mode"],"Release provenance mismatch")
    def get(kind,namespace,name):
        require((kind,namespace,name) in indexed,f"Missing {kind}/{namespace}/{name}")
        return indexed[kind,namespace,name]
    expected_count=0
    for role,component,port,uid in (("ui","frontend",3000,1000),("api","backend",8000,10001)):
        namespace=ns(env,role);name=NAMES[role]
        namespace_obj=get("Namespace",None,namespace);expected_count+=1
        require(namespace_obj["metadata"]["labels"]["pod-security.kubernetes.io/enforce"]=="restricted","Namespace restricted security missing")
        dep=get("Deployment",namespace,name)["spec"];expected_count+=1
        pod=dep["template"]["spec"];selector={"app.kubernetes.io/name":name}
        require(dep["selector"]["matchLabels"]==selector and all(podval==dep["template"]["metadata"]["labels"].get(k) for k,podval in selector.items()),"Deployment selector mismatch")
        require("replicas" not in dep,"HPA owns replicas; GitOps must not pin them")
        require(dep["strategy"]=={"type":"RollingUpdate","rollingUpdate":{"maxSurge":1,"maxUnavailable":0}},"Rolling availability policy altered")
        require(pod["automountServiceAccountToken"] is False and pod["serviceAccountName"]==name and not pod.get("hostNetwork") and not pod.get("hostPID") and not pod.get("hostIPC"),"Pod identity or host isolation mismatch")
        require(pod.get("nodeSelector",{}).get("kubernetes.io/arch")=="amd64","Runtime architecture mismatch")
        require(len(pod["containers"])==1 and not pod.get("initContainers") and not pod.get("ephemeralContainers"),"Unexpected container")
        c=pod["containers"][0];expected=record["images"][component]["repository"]+"@"+record["images"][component]["digest"]
        require(c["image"]==expected,"Image does not match release lock")
        require(c["ports"]==[{"name":"http","containerPort":port,"protocol":"TCP"}],"Container port mismatch")
        sec=c["securityContext"]
        require(sec.get("runAsNonRoot") is True and sec.get("runAsUser")==uid and sec.get("runAsGroup")==uid and sec.get("allowPrivilegeEscalation") is False and sec.get("readOnlyRootFilesystem") is True and sec.get("capabilities",{}).get("drop")==["ALL"] and not sec.get("privileged"),"Container hardening mismatch")
        require(pod["securityContext"]["seccompProfile"]["type"]=="RuntimeDefault","Seccomp missing")
        require(all("emptyDir" in v and "hostPath" not in v for v in pod["volumes"]),"Only ephemeral volumes allowed")
        cpu,mem,limit_cpu,limit_mem={"dev":("100m","128Mi","500m","384Mi"),"qa":("150m","192Mi","750m","512Mi"),"prod":("250m","256Mi","1000m","768Mi")}[env]
        require(c["resources"]=={"requests":{"cpu":cpu,"memory":mem},"limits":{"cpu":limit_cpu,"memory":limit_mem}},"Environment CPU/memory settings altered")
        for kind,path in (("startupProbe","/health/startup"),("livenessProbe","/health/live"),("readinessProbe","/health/ready")):
            require(c[kind]["httpGet"]=={"path":path,"port":"http"},"Probe mismatch")
        require(pod["terminationGracePeriodSeconds"]>=25,"Graceful termination missing")
        require({x["topologyKey"] for x in pod["topologySpreadConstraints"]}=={"topology.kubernetes.io/zone","kubernetes.io/hostname"},"Topology spread missing")
        svc=get("Service",namespace,name)["spec"];expected_count+=1
        require(svc.get("type")=="ClusterIP" and svc.get("selector")==selector and svc["ports"]==[{"name":"http","port":port,"targetPort":"http","protocol":"TCP"}] and not svc.get("externalIPs") and not svc.get("externalName"),"Service exposure or port/selector mismatch")
        sa=get("ServiceAccount",namespace,name);expected_count+=1
        require(sa.get("automountServiceAccountToken") is False and not sa.get("secrets"),"Service account needs no app token yet")
        confname=c["envFrom"][0]["configMapRef"]["name"];cm=get("ConfigMap",namespace,confname);expected_count+=1
        require(c["envFrom"]==[{"configMapRef":{"name":confname}}] and "env" not in c and confname.startswith(name+"-config-"),"Unexpected runtime config source")
        data=cm["data"];want={"ENVIRONMENT":env}
        want.update({"INTERNAL_API_URL":f"http://studio-analytics-api.{ns(env,'api')}.svc.cluster.local:8000"} if role=="ui" else {"APP_PROFILE":"local-demo"})
        require(data==want,"Runtime config mismatch (secrets and external paths forbidden)")
        hpa=get("HorizontalPodAutoscaler",namespace,name)["spec"];expected_count+=1
        minrep,maxrep={"dev":(1,3),"qa":(2,4),"prod":(2,6)}[env]
        require((hpa["minReplicas"],hpa["maxReplicas"])==(minrep,maxrep) and hpa["scaleTargetRef"]["name"]==name and hpa["metrics"][0]["resource"]["name"]=="cpu","HPA configuration mismatch")
        pdb=get("PodDisruptionBudget",namespace,name)["spec"];expected_count+=1
        require(pdb=={"minAvailable":0 if env=="dev" else 1,"selector":{"matchLabels":selector}},"PDB configuration mismatch")
        deny=get("NetworkPolicy",namespace,"default-deny")["spec"];expected_count+=1
        require(deny=={"podSelector":{},"policyTypes":["Ingress","Egress"]},"Default-deny replaced")
        dns=get("NetworkPolicy",namespace,"allow-dns")["spec"];expected_count+=1
        expected_dns={"podSelector":{"matchLabels":selector},"policyTypes":["Egress"],"egress":[{"to":[{"namespaceSelector":{"matchLabels":{"kubernetes.io/metadata.name":"kube-system"}},"podSelector":{"matchLabels":{"k8s-app":"kube-dns"}}}],"ports":[{"protocol":"UDP","port":53},{"protocol":"TCP","port":53}]}]}
        require(dns==expected_dns,"DNS egress broadened")
        other="api" if role=="ui" else "ui";direction="egress" if role=="ui" else "ingress"
        cross=get("NetworkPolicy",namespace,"ui-to-api" if role=="ui" else "api-from-ui")["spec"];expected_count+=1
        peer={"namespaceSelector":{"matchLabels":{"kubernetes.io/metadata.name":ns(env,other)}},"podSelector":{"matchLabels":{"app.kubernetes.io/name":NAMES[other]}}}
        require(cross=={"podSelector":{"matchLabels":selector},"policyTypes":[direction.title()],direction:[{"to" if role=="ui" else "from":[peer],"ports":[{"protocol":"TCP","port":8000}]}]},"UI/API network policy broadened/crossed environment")
        if role=="ui" and env=="dev":
            smoke=get("NetworkPolicy",namespace,"ui-from-sandbox-smoke")["spec"];expected_count+=1
            require(smoke=={"podSelector":{"matchLabels":selector},"policyTypes":["Ingress"],"ingress":[{"from":[{"podSelector":{"matchLabels":{"studio-analytics/test-client":"approved"}}}],"ports":[{"protocol":"TCP","port":3000}]}]},"Smoke selector broadened")
    require(len(docs)==expected_count,"Unexpected additional Kubernetes object")
    return {"environment":env,"objects":len(docs),"mode":mode,"images":record["images"],"result":"PASS (static only)"}

if __name__=="__main__":
    from render_overlay import read_record
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument("--env",required=True,choices=("dev","qa","prod"));p.add_argument("--mode",choices=("preview","sandbox"),default="preview");p.add_argument("--file",type=Path,required=True);a=p.parse_args()
    try:
        rec,_=read_record(a.repo,a.env,a.mode)
        print(json.dumps(validate_manifest(a.file.read_text(),a.env,rec,a.mode),indent=2))
    except (ValueError,OSError,KeyError,TypeError,yaml.YAMLError) as e:p.exit(2,f"BLOCKED: {e}\n")
