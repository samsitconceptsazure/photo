#!/usr/bin/env python3
"""Render explicit sandbox administration files. No kubectl / AWS calls."""
import argparse,json,re
from pathlib import Path
import yaml
from argocd_generate import ENVS,ns,policy_check
from release_contract import require
NS="argocd"
SERVER="https://kubernetes.default.svc"
KINDS=[("","ConfigMap"),("","ServiceAccount"),("","Service"),("","Pod"),("apps","Deployment"),("apps","ReplicaSet"),("autoscaling","HorizontalPodAutoscaler"),("policy","PodDisruptionBudget"),("networking.k8s.io","NetworkPolicy"),("batch","Job")]
def project(env,repo,observer,operator):
    name=f"studio-analytics-{env}"
    roles=[{"name":"observer","description":"Read status and logs only","groups":[observer],"policies":[f"p, proj:{name}:observer, applications, get, {name}/{name}, allow",f"p, proj:{name}:observer, logs, get, {name}/{name}, allow"]}]
    if env!="dev":
        roles.append({"name":"operator","description":"Authorized full sync after release evidence; no override or update","groups":[operator],"policies":[f"p, proj:{name}:operator, applications, get, {name}/{name}, allow",f"p, proj:{name}:operator, applications, sync, {name}/{name}, allow",f"p, proj:{name}:operator, logs, get, {name}/{name}, allow"]})
    return {"apiVersion":"argoproj.io/v1alpha1","kind":"AppProject","metadata":{"name":name,"namespace":NS},"spec":{"description":"Dedicated training sandbox only","sourceRepos":[repo],"destinations":[{"server":SERVER,"namespace":ns(env,role)} for role in ("ui","api")],"clusterResourceWhitelist":[],"clusterResourceBlacklist":[{"group":"*","kind":"*"}],"namespaceResourceWhitelist":[{"group":g,"kind":k} for g,k in KINDS],"roles":roles}}
def application(env,repo):
    name=f"studio-analytics-{env}"
    sync={"syncOptions":["CreateNamespace=false","RespectIgnoreDifferences=true","FailOnSharedResource=true","PruneLast=true"]}
    if env=="dev":sync["automated"]={"prune":False,"selfHeal":True,"allowEmpty":False}
    return {"apiVersion":"argoproj.io/v1alpha1","kind":"Application","metadata":{"name":name,"namespace":NS},"spec":{"project":name,"source":{"repoURL":repo,"targetRevision":"main","path":".","plugin":{"name":"studio-lock-v1"}},"destination":{"server":SERVER,"namespace":ns(env,"ui")},"syncPolicy":sync,"revisionHistoryLimit":10,"ignoreDifferences":[{"group":"apps","kind":"Deployment","jsonPointers":["/spec/replicas"]}]}}
def bootstrap(env):
    objects=[]
    for role in ("ui","api"):
        namespace=ns(env,role)
        labels={"studio-analytics/environment":env,"studio-analytics/component":role,"pod-security.kubernetes.io/enforce":"restricted","pod-security.kubernetes.io/enforce-version":"v1.32","pod-security.kubernetes.io/audit":"restricted","pod-security.kubernetes.io/warn":"restricted"}
        objects.extend([{"apiVersion":"v1","kind":"Namespace","metadata":{"name":namespace,"labels":labels}},
            {"apiVersion":"v1","kind":"ServiceAccount","metadata":{"name":"studio-analytics-hooks","namespace":namespace},"automountServiceAccountToken":False}])
        selector={"matchLabels":{"studio-analytics/hook":"studio-analytics-smoke" if role=="ui" else "studio-analytics-preflight"}}
        # PreSync job has no network; hook-specific isolation precedes first app sync.
        spec={"podSelector":selector,"policyTypes":["Ingress","Egress"]}
        if role=="ui":
            spec["egress"]=[{"to":[{"namespaceSelector":{"matchLabels":{"kubernetes.io/metadata.name":"kube-system"}},"podSelector":{"matchLabels":{"k8s-app":"kube-dns"}}}],"ports":[{"protocol":"UDP","port":53},{"protocol":"TCP","port":53}]},{"to":[{"podSelector":{"matchLabels":{"app.kubernetes.io/name":"studio-analytics-ui"}}}],"ports":[{"protocol":"TCP","port":3000}]}]
        objects.append({"apiVersion":"networking.k8s.io/v1","kind":"NetworkPolicy","metadata":{"name":"studio-hook-egress","namespace":namespace},"spec":spec})
        if role=="ui":
            objects.append({"apiVersion":"networking.k8s.io/v1","kind":"NetworkPolicy","metadata":{"name":"studio-ui-from-hook","namespace":namespace},"spec":{"podSelector":{"matchLabels":{"app.kubernetes.io/name":"studio-analytics-ui"}},"policyTypes":["Ingress"],"ingress":[{"from":[{"podSelector":{"matchLabels":{"studio-analytics/hook":"studio-analytics-smoke"}}}],"ports":[{"protocol":"TCP","port":3000}]}]}})
    return objects
def repo_patch(image,pvc):
    vol=[{"name":"studio-cmp-tmp","emptyDir":{"sizeLimit":"512Mi"}},{"name":"studio-cmp-evidence","persistentVolumeClaim":{"claimName":pvc,"readOnly":True}},{"name":"studio-cmp-policy","configMap":{"name":"studio-cmp-policy"}}]
    mounts=[{"name":"var-files","mountPath":"/var/run/argocd"},{"name":"plugins","mountPath":"/home/argocd/cmp-server/plugins"},{"name":"studio-cmp-tmp","mountPath":"/tmp"},{"name":"studio-cmp-evidence","mountPath":"/approved-evidence","readOnly":True},{"name":"studio-cmp-policy","mountPath":"/studio-policy","readOnly":True}]
    c={"name":"studio-lock-cmp","image":image,"imagePullPolicy":"IfNotPresent","command":["/var/run/argocd/argocd-cmp-server"],"securityContext":{"runAsNonRoot":True,"runAsUser":999,"runAsGroup":999,"allowPrivilegeEscalation":False,"readOnlyRootFilesystem":True,"capabilities":{"drop":["ALL"]},"seccompProfile":{"type":"RuntimeDefault"}},"volumeMounts":mounts,"resources":{"requests":{"cpu":"100m","memory":"128Mi"},"limits":{"cpu":"1","memory":"512Mi"}},"env":[{"name":"HOME","value":"/tmp"}]}
    return {"spec":{"template":{"spec":{"containers":[c],"volumes":vol}}}}
def verify_inputs(repo,image,pvc,policy,observer,operator,envs):
    require(re.fullmatch(r"https://bitbucket\.org/[a-zA-Z0-9_-]+/samsitconcepts-studio-analytics-gitops(?:\.git)?",repo or ""),"Exact approved Bitbucket HTTPS repo, no credentials")
    require(re.fullmatch(r"[0-9]{12}\.dkr\.ecr\.us-east-1\.amazonaws\.com/studio-analytics-[a-z0-9-]+-cmp@sha256:[a-f0-9]{64}",image or ""),"Digest-pinned approved CMP image required")
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}",pvc or ""),"Dedicated evidence PVC name required")
    require(set(envs)<=set(ENVS) and len(envs)==len(set(envs)) and "dev" in envs,"Enable DEV first")
    require("prod" not in envs or "qa" in envs,"Enable QA before PROD")
    for e in envs:policy_check(policy,e)
    require(image.startswith(policy["sandbox_account"]+".dkr.ecr.us-east-1.amazonaws.com/"),"CMP registry account mismatch")
    require(image.split("/")[-1].startswith(policy["ecr_prefix"]+"-cmp@"),"CMP repository prefix mismatch")
    require(policy["enabled_environments"]==envs,"Policy must explicitly enable exactly selected environments")
    require(all(re.fullmatch(r"[a-zA-Z0-9_.:@/-]{1,128}",x or "") for x in (observer,operator)) and observer!=operator,"Distinct external group identifiers required")
def render(out,repo,image,pvc,policy,observer,operator,envs):
    verify_inputs(repo,image,pvc,policy,observer,operator,envs)
    out.mkdir(parents=True,exist_ok=False)
    def write(name,docs):
        (out/name).write_text(yaml.safe_dump_all(docs,sort_keys=False))
    write("platform-prerequisites.yaml",[o for e in envs for o in bootstrap(e)])
    write("projects.yaml",[project(e,repo,observer,operator) for e in envs])
    for e in envs:write(f"application-{e}.yaml",[application(e,repo)])
    write("studio-cmp-policy.yaml",[{"apiVersion":"v1","kind":"ConfigMap","metadata":{"name":"studio-cmp-policy","namespace":NS},"data":{"policy.json":json.dumps(policy,sort_keys=True)}}])
    (out/"repo-server-patch.json").write_text(json.dumps(repo_patch(image,pvc),indent=2))
    # Do not overwrite shared installation settings. Apply only to dedicated instance.
    for name,data in (("argocd-cm",{"application.resourceTrackingMethod":"annotation","application.sync.requireOverridePrivilegeForRevisionSync":"true"}),("argocd-rbac-cm",{"policy.default":"role:studio-noaccess"})):
        (out/(name+"-patch.json")).write_text(json.dumps({"data":data},indent=2))
    (out/"NOT-APPLIED.txt").write_text("Generated only. Validate dedicated sandbox ownership and approved release evidence before installation. No application was synced.\n")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("repo-url","cmp-image","evidence-pvc","observer-group","operator-group"):p.add_argument("--"+arg,required=True)
    p.add_argument("--policy",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--environments",nargs="+",choices=ENVS,default=["dev"]);a=p.parse_args()
    try:render(a.out,a.repo_url,a.cmp_image,a.evidence_pvc,json.loads(a.policy.read_text()),a.observer_group,a.operator_group,a.environments)
    except (ValueError,OSError,KeyError,TypeError) as e:p.exit(2,f"BLOCKED: {e}\n")
    print("Review-only administration files generated; nothing applied.")
if __name__=="__main__":main()
