#!/usr/bin/env python3
"""Trusted, offline Argo CMP. Never execute checkout scripts; stdout YAML only."""
import hashlib,json,os,re,sys,tempfile
from pathlib import Path
import yaml
from gitops_release import check_lock,read_lock,require
from render_overlay import build,check_registry_scope,expected_ref
from validate_render import validate_manifest,ns
from release_contract import COMPONENTS
import subprocess
from security_profile import load_profile, transform
import release_assurance as assurance

ENVS=("dev","qa","prod")
APP_NAMES={f"studio-analytics-{e}":e for e in ENVS}
BASE=Path("/opt/studio")
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":")).encode()
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def checked_json(path):
    require(path.is_file() and not path.is_symlink(),"Required trusted JSON missing")
    return json.loads(path.read_text())

def manifest_files(root):
    # No source-supplied code, plugins, remote bases, extra patches or symlinks.
    files={}
    for sub in ("base","overlays","runtime_security"):
        if sub=="runtime_security" and not (root/sub).exists():continue
        base=root/sub
        require(base.is_dir() and not base.is_symlink(),"Missing manifest tree")
        for p in base.rglob("*"):
            require(not p.is_symlink(),"Symlink prohibited in desired-state tree")
            if p.is_file() and p.suffix.lower() in (".yaml",".yml",".json") and p.name!="release-lock.json":
                files[p.relative_to(root).as_posix()]=sha(p)
    require(files,"Empty manifest tree")
    return files

def config_fingerprint(root):return digest(manifest_files(root))
def policy_check(policy,env):
    fields={"schema_version","sandbox_account","ecr_prefix","public_key_sha256","enabled_environments","scope"}
    require(set(policy) in (fields,fields|{"release_assurance"}),"Invalid trusted policy")
    if "release_assurance" in policy: assurance.validate_policy(policy["release_assurance"])
    require(policy["schema_version"]==1 and policy["scope"]=="dedicated-training-sandbox","Sandbox only")
    enabled=policy["enabled_environments"]
    require(isinstance(enabled,list) and len(enabled)==len(set(enabled)) and set(enabled)<=set(ENVS) and env in enabled,"Environment not enabled")
    require(re.fullmatch(r"[0-9a-f]{64}",policy["public_key_sha256"] or "") is not None,"Independent key fingerprint required")

def approval_check(lock,env,fingerprint,approval):
    require(isinstance(approval,dict) and set(approval)=={"schema_version","environment","lock_sha256","config_sha256","decision","change_ticket","evidence_ref","upstream_validation","reviewers"},"Invalid approval record")
    require(approval["schema_version"]==1 and approval["environment"]==env and approval["decision"]=="APPROVED","Approval denied or wrong environment")
    require(approval["lock_sha256"]==digest(lock) and approval["config_sha256"]==fingerprint,"Approval does not bind exact lock and trusted config")
    require(approval["evidence_ref"]==lock["change"]["evidence_ref"],"Evidence reference mismatch")
    require(re.fullmatch(r"[A-Z][A-Z0-9]{1,9}-[0-9]+",approval["change_ticket"] or ""), "Change ticket required")
    reviewers=approval["reviewers"]
    require(isinstance(reviewers,list) and len(reviewers)>=2 and all(isinstance(x,str) and x.strip() and len(x)<=128 for x in reviewers) and len(set(reviewers))==len(reviewers),"Two distinct reviewer references required")
    expected="RECOVERY_REVIEW" if lock["change"]["action"]=="rollback" else {"qa":"DEV_SMOKE_PASS","prod":"QA_REGRESSION_PASS"}[env]
    require(approval["upstream_validation"]==expected,"Upstream validation or recovery decision missing")

def prereq_and_smoke_scripts(env,record):
    # Backend container carries release metadata. PreSync is NOT a DB migration.
    expected={"APP_VERSION":record["version"][1:],"GIT_COMMIT":record["source_commit"],"BUILD_NUMBER":str(record["build_number"])}
    pre=f"import os\nexpected={expected!r}\nif any(os.getenv(k)!=v for k,v in expected.items()): raise SystemExit('release metadata mismatch')\nprint('PreSync metadata verified; no database operation')\n"
    base=f"http://studio-analytics-ui.{ns(env,'ui')}.svc.cluster.local:3000"
    post=f"""import json, urllib.request
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
op=urllib.request.build_opener(urllib.request.ProxyHandler({{}}),NoRedirect())
base={base!r}
def get(path):
    with op.open(base+path,timeout=5) as r:
        if r.status!=200: raise RuntimeError('unhealthy')
        return r.read(262144)
def demand(v):
    if not v: raise RuntimeError('Smoke gate failed')
for path in ('/health/startup','/health/live','/health/ready'):
    demand(json.loads(get(path)).get('status') in ('ok','ready'))
d=json.loads(get('/health/dependencies'))
demand(d.get('status')=='ready' and d.get('api')=='ready')
v=json.loads(get('/version'))
demand(v.get('git_commit')=={record['source_commit']!r} and v.get('version')=={record['version'][1:]!r} and str(v.get('build_number'))=={str(record['build_number'])!r})
html=get('/').decode()
demand('API connected' in html and 'SYN-1001' in html and 'API unavailable' not in html)
print('PostSync smoke PASS; private synthetic data, not DB/SSO/ECR validation')
"""
    return pre,post

def hook(env,record,phase,code):
    role="api" if phase=="PreSync" else "ui"
    name="studio-analytics-preflight" if phase=="PreSync" else "studio-analytics-smoke"
    label={"studio-analytics/hook":name}
    return {"apiVersion":"batch/v1","kind":"Job","metadata":{"name":name,"namespace":ns(env,role),"annotations":{"argocd.argoproj.io/hook":phase,"argocd.argoproj.io/sync-wave":"-1" if phase=="PreSync" else "10","argocd.argoproj.io/hook-delete-policy":"BeforeHookCreation,HookSucceeded","studio-analytics/source-commit":record["source_commit"],"studio-analytics/release-version":record["version"]}},"spec":{"backoffLimit":0,"activeDeadlineSeconds":180,"template":{"metadata":{"labels":label},"spec":{"restartPolicy":"Never","automountServiceAccountToken":False,"serviceAccountName":"studio-analytics-hooks","nodeSelector":{"kubernetes.io/arch":"amd64","kubernetes.io/os":"linux"},"securityContext":{"runAsNonRoot":True,"runAsUser":10001,"runAsGroup":10001,"seccompProfile":{"type":"RuntimeDefault"}},"containers":[{"name":"check","image":expected_ref(record,"backend"),"imagePullPolicy":"IfNotPresent","command":["python","-c",code],"securityContext":{"runAsNonRoot":True,"runAsUser":10001,"runAsGroup":10001,"allowPrivilegeEscalation":False,"readOnlyRootFilesystem":True,"capabilities":{"drop":["ALL"]}},"resources":{"requests":{"cpu":"50m","memory":"64Mi"},"limits":{"cpu":"200m","memory":"128Mi"}}}]}}}}

def sequence(raw,env,record):
    validate_manifest(raw,env,record,"sandbox")
    docs=[]
    for obj in yaml.safe_load_all(raw):
        if not obj or obj["kind"]=="Namespace":continue
        kind=obj["kind"];m=obj["metadata"]
        # Namespace, hook SA and hook network policies are platform-owned.
        if kind in ("ConfigMap","ServiceAccount","NetworkPolicy","Service"):wave=-2
        elif kind=="Deployment":wave=0 if m["namespace"]==ns(env,"api") else 1
        else:wave=2
        m["annotations"]["argocd.argoproj.io/sync-wave"]=str(wave)
        docs.append(obj)
    pre,post=prereq_and_smoke_scripts(env,record)
    docs.extend([hook(env,record,"PreSync",pre),hook(env,record,"PostSync",post)])
    require(len(docs)==(21 if env=="dev" else 20) and not any(x["kind"]=="Namespace" for x in docs),"Unexpected final resources")
    return yaml.safe_dump_all(docs,sort_keys=False)

def generate(checkout, trusted, store, policy, app_name, kustomize="kustomize"):
    from observability import inject
    require(app_name in APP_NAMES,"Unexpected Application identity")
    env=APP_NAMES[app_name];policy_check(policy,env)
    # Compare exact config to the independently built image; use the latter to render.
    require(manifest_files(checkout)==manifest_files(trusted),"Config differs from reviewed CMP bundle")
    fingerprint=config_fingerprint(trusted)
    lock_path=checkout/"overlays"/env/"release-lock.json"
    require(not lock_path.is_symlink(),"Lock symlink forbidden")
    lock=read_lock(checkout,env)
    record=lock["release"]
    require(record is not None,"Uninitialized release: no manifests emitted")
    check_registry_scope(record,policy["sandbox_account"],policy["ecr_prefix"])
    evidence=store/"releases"/digest(record)
    require(evidence.is_dir() and not evidence.is_symlink(),"Signed release evidence unavailable")
    require(not any(x.is_symlink() for x in evidence.rglob("*")),"Evidence symlink forbidden")
    require(checked_json(evidence/"release.json")==record,"Evidence release differs from lock")
    verifier=trusted.parent/"app"/"scripts"/"security_gate.py"
    ret=subprocess.run([sys.executable,str(verifier),"verify","--out",str(evidence),"--public-key-sha256",policy["public_key_sha256"]],capture_output=True,text=True,timeout=90)
    require(ret.returncode==0,"Signature/evidence verification failed")
    authorization=None
    if env=="dev" and lock["change"]["action"]=="promote":
        require(lock["change"]["evidence_ref"]==f"EVIDENCE:build-{record['build_number']}-{sha(evidence/'security-envelope.json')[:12]}","DEV lock not tied to signed envelope")
    else:
        legacy=checked_json(store/"approvals"/f"{env}.json")
        approval_check(lock,env,fingerprint,legacy)
        if "release_assurance" in policy:
            authorization=assurance.verify(lock,fingerprint,store/"assurance"/digest(lock),policy["release_assurance"],legacy,sha(evidence/"security-envelope.json"))
    # Independently baked M05 renderer, no Git checkout executable code or inputs aside from lock.
    raw=build(trusted,env,record,"sandbox","committed-lock",kustomize)
    profile=load_profile(trusted,env,policy["sandbox_account"])
    rendered=sequence(raw,env,record)
    result=transform(rendered,env,profile)
    if authorization is not None:
        result=apply_assurance(result,rendered,env,record,lock,authorization)
    return inject(result,trusted,env,record)

def apply_assurance(result,rendered,env,record,lock,authorization):
    docs=list(yaml.safe_load_all(result))
    if lock["change"]["action"]=="rollback":
        # Application rollback must not mutate the database, including in secure DEV.
        pre=next(x for x in yaml.safe_load_all(rendered) if x["kind"]=="Job" and x["metadata"]["annotations"]["argocd.argoproj.io/hook"]=="PreSync")
        docs=[pre if x["kind"]=="Job" and x["metadata"]["name"]=="studio-analytics-preflight" else x for x in docs]
    window=hook(env,record,"PreSync",assurance.window_code(authorization))
    window["metadata"]["name"]="studio-analytics-release-window"
    window["metadata"]["annotations"]["argocd.argoproj.io/sync-wave"]="-5"
    # Keeps preflight label, no token and no egress under existing platform policy.
    docs.append(window)
    return yaml.safe_dump_all(docs,sort_keys=False)

def live_policy_check(checkout, policy, app_name):
    require(app_name in APP_NAMES,"Unexpected Application identity")
    env=APP_NAMES[app_name]
    lock=read_lock(checkout,env)
    if env!="dev" or (lock["change"] and lock["change"]["action"]=="rollback"):
        require("release_assurance" in policy,"M09 trusted release assurance policy required for QA/PROD and rollback")

def main():
    try:
        policy=json.loads(Path("/studio-policy/policy.json").read_text())
        app_name=os.environ.get("ARGOCD_APP_NAME")
        live_policy_check(Path.cwd(),policy,app_name)
        result=generate(Path.cwd(),BASE/"gitops",Path("/approved-evidence"),policy,app_name)
        sys.stdout.write(result)
    except Exception as e:
        # Don't log secrets or evidence payloads. Exit nonzero, never return empty success.
        msg=str(e) if isinstance(e,ValueError) else type(e).__name__
        print("Studio CMP blocked: "+msg[:300],file=sys.stderr)
        return 2
    return 0
if __name__=="__main__":sys.exit(main())
