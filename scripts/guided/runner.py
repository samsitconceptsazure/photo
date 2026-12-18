#!/usr/bin/env python3
"""Cumulative local training runner. External acceptance is separately attested.
No AWS API mutation, Terraform apply, kubectl apply, push, or Argo sync is automated.
"""
from __future__ import annotations
import argparse, contextlib, csv, datetime as dt, hashlib, json, os, platform, re, shutil, subprocess, sys, time, uuid
from pathlib import Path
from catalog import APP, GITOPS, INFRA, ROOT, STAGES, spec, project

STATE = ROOT/".guided-state"
SCHEMA=1
PYTHON=sys.executable

class Blocked(RuntimeError): pass
def demand(ok,msg):
    if not ok: raise Blocked(msg)
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def atomic(path,obj):
    tmp=path.with_name(path.name+"."+uuid.uuid4().hex+".tmp")
    with tmp.open("x",encoding="utf-8") as f: json.dump(obj,f,indent=2); f.write("\n")
    os.replace(tmp,path)
def read(path):
    demand(path.is_file() and not path.is_symlink(),f"Unsafe JSON state path: {path.name}")
    try: return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError,OSError) as ex: raise Blocked(f"Invalid local state file: {path.name}") from ex
def private_dir(p):
    demand(not p.is_symlink(),f"Refusing symbolic-link state directory: {p}")
    p.mkdir(mode=0o700,exist_ok=True)
    demand(p.is_dir() and not p.is_symlink(),"State directory invalid")
    return p
def moddir(n): return private_dir(STATE/f"M{n:02d}")
def active(n): return moddir(n)/"active.json"
def runpath(n,rid):
    demand(isinstance(rid,str) and re.fullmatch(r"[0-9a-f]{32}",rid),"Invalid run ID")
    p=moddir(n)/rid
    demand(p.is_dir() and not p.is_symlink(),"Run directory missing or unsafe")
    return p
def source_hash():
    """Hash bounded shipped paths; never scan .git, secrets, local logs or dependencies."""
    h=hashlib.sha256()
    for line in (ROOT/"scripts/guided/source-paths.txt").read_text().splitlines():
        p=ROOT/line
        demand(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT),
               f"Tracked source missing or unsafe: {line}")
        h.update(line.encode()+b"\0"+sha(p).encode()+b"\n")
    return h.hexdigest()
def chain(n):
    prev=None
    for i in range(1,n+1):
        p=active(i)
        demand(p.is_file() and not p.is_symlink(),f"Complete Project {i:02d} first")
        ob=read(p); r=runpath(i,ob.get("run_id"))
        cp=r/"checkpoint.json"
        demand(cp.is_file() and not cp.is_symlink(),"Checkpoint missing")
        data=read(cp)
        demand(data.get("schema")==SCHEMA and data.get("module")==i and data.get("run_id")==ob["run_id"] and data.get("status")=="LOCAL_COMPLETE_EXTERNAL_PENDING","Prior project not locally complete")
        demand(data.get("predecessor")==prev,"Prior checkpoint chain changed; restart dependent project(s)")
        for f,digest in data["evidence"].items():
            item=r/f
            demand(item.is_file() and not item.is_symlink() and item.resolve().is_relative_to(r) and sha(item)==digest,
                   f"Project {i:02d} evidence missing or changed: {f}")
        prev=sha(cp)
    return prev
@contextlib.contextmanager
def lock():
    private_dir(STATE)
    p=STATE/"runner.lock"
    try: fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError: raise Blocked("Another runner or stale lock exists; inspect owner/PID before manually removing runner.lock")
    try:
        os.write(fd,f"pid={os.getpid()} utc={utc()}\n".encode()); os.close(fd); yield
    finally: p.unlink(missing_ok=True)
def safe_env():
    env=os.environ.copy()
    # Local fixtures must not see production credentials, endpoint overrides or app secrets.
    for k in list(env):
        if k.startswith(("AWS_","BITBUCKET_","DATABRICKS_","GOOGLE_","OIDC_","STUDIO_","M07_","M08_","M09_","M10_","CI_","ARGOCD_","TF_","KUBE","DATABASE_","PG","S3_","BEDROCK_","COSIGN_","GITOPS_","GIT_")) or k in ("APP_PROFILE","APP_VERSION","INTERNAL_API_URL","LLM_BASE_URL","OPENAI_API_KEY","SSLKEYLOGFILE","SSH_AUTH_SOCK"):
            env.pop(k,None)
    env.update(PYTHONDONTWRITEBYTECODE="1",NEXT_TELEMETRY_DISABLED="1",AWS_EC2_METADATA_DISABLED="true",APP_PROFILE="local-demo")
    return env
def backend_python():
    return str(Path(os.environ.get("GUIDED_BACKEND_PYTHON", STATE/"venv/bin/python")).absolute())
def tool(name):
    demand(shutil.which(name),f"Missing {name}; install approved toolchain per docs/PREREQUISITES.md")
def run_cmd(log, label, args, cwd=ROOT, extra=None, timeout=1200):
    # Commands use fixed argv, never shell interpolation or user-supplied arbitrary scripts.
    args=[str(a) for a in args]
    with log.open("a",encoding="utf-8") as f:
        f.write(f"\n--- {label} | {utc()} ---\n"); f.flush()
        print("  "+label,flush=True)
        try:
            p=subprocess.run(args,cwd=cwd,env={**safe_env(),**(extra or {})},stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
        except subprocess.TimeoutExpired as ex:
            raise Blocked(f"{label} timed out; inspect private {log.name}") from ex
        f.write(f"\nexit={p.returncode}\n")
    demand(p.returncode==0,f"{label} failed ({p.returncode}); inspect {log}")
def check_versions():
    demand(sys.version_info[:2]==(3,12),"Use CPython 3.12 (Linux amd64)")
    demand(platform.system()=="Linux" and platform.machine()=="x86_64","Locked host dependencies require Linux amd64; use a Linux VM/approved amd64 environment")
    tool("node");tool("npm");tool("git");tool("bash")
    demand(subprocess.run(["node","-e","if(process.versions.node.split('.')[0]!=='22')process.exit(1)"],env=safe_env()).returncode==0,"Node 22 required")
def verify_py(log):
    p=backend_python()
    demand(Path(p).is_file(),"Backend venv missing; run Project 01 with --install-deps or set GUIDED_BACKEND_PYTHON to approved lock-built interpreter")
    script="""import importlib.metadata as m, re,sys,pathlib
assert sys.version_info[:2]==(3,12)
for line in pathlib.Path(sys.argv[1]).read_text().splitlines():
 x=re.match(r'^([A-Za-z0-9_.-]+)==([^ ]+)',line)
 if x: assert m.version(x[1])==x[2], f'Version mismatch: {x[1]}'
print('Installed Python versions match all pinned lock entries (not a provenance attestation)')
"""
    run_cmd(log,"Check pinned backend versions",[p,"-c",script,APP/"backend/requirements-dev.lock"])
    run_cmd(log,"Python dependency consistency",[p,"-m","pip","check"])
def verify_node(log):
    f=APP/"frontend"
    demand((f/"node_modules").is_dir(),"Frontend dependencies absent; use --install-deps")
    run_cmd(log,"Check installed Node dependency graph",["npm","ls","--all"],f)
    script="""const fs=require('fs'),path=require('path');const p=JSON.parse(fs.readFileSync('package-lock.json'));let n=0;
for(const [k,v] of Object.entries(p.packages)){if(!k||!v.version)continue;const f=path.join(k,'package.json');if(!fs.existsSync(f)){if(v.optional)continue;throw Error('missing '+k)};const x=JSON.parse(fs.readFileSync(f));if(x.version!==v.version)throw Error('version mismatch '+k);n++}console.log('Installed package versions match lock entries:',n);"""
    run_cmd(log,"Verify installed frontend lock versions",["node","-e",script],f)
def local_unit(log,cwd,pattern):
    run_cmd(log,f"{cwd.name}: {pattern}",[PYTHON,"-m","unittest","discover","-s","tests","-p",pattern,"-v"],cwd)
def backend(log,*files):
    run_cmd(log,"Backend pytest",[backend_python(),"-m","pytest","-q","-p","no:cacheprovider",*files],APP/"backend")
def frontend(log,build=True):
    for task in (["lint","test","build","typecheck"] if build else ["lint","test","typecheck"]):
        run_cmd(log,"Frontend "+task,["npm","run",task],APP/"frontend")
def smoke(log,script,run):
    # Bind check avoids accidentally exercising an existing local service.
    import socket
    ports=[]
    for _ in range(2):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0)); ports.append(sock.getsockname()[1])
    demand(ports[0]!=ports[1],"Port selection collision; retry")
    run_cmd(log,"Actual loopback app smoke",[PYTHON,script,"--python",backend_python(),"--node",shutil.which("node"),"--ui-port",ports[0],"--api-port",ports[1]],timeout=180)
def check_source(log,n):
    for cwd in (APP,GITOPS,INFRA):
        local_unit(log,cwd,"test_source_policy.py")
def phase(n,stage,log,r,args):
    if stage=="preflight":
        check_versions()
        for p in (APP,GITOPS,INFRA):
            demand(p.is_dir() and not p.is_symlink(),"Expected original repository directories")
        for lab in spec(n)["labs"]:
            demand((ROOT/f"docs/labs/LAB-{lab:02d}.md").is_file(),"Original lab missing")
        if n>=5:
            for x in ("kustomize","kubeconform","conftest","cosign"):tool(x)
            run_cmd(log,"Verify PyYAML lock",[PYTHON,"-c","import yaml;assert yaml.__version__=='6.0.3'"])
        # Docker/PostgreSQL live proof is optional in local mode and remains an explicit gap.
        if args.docker:
            tool("docker")
            demand(not os.environ.get("DOCKER_HOST") and not os.environ.get("DOCKER_CONTEXT"),"Refusing overridden Docker host/context")
            # A remote Docker daemon is not a local sandbox.
            result=subprocess.check_output(["docker","context","inspect","--format","{{.Endpoints.docker.Host}}"],text=True,env=safe_env()).strip()
            demand(result.startswith("unix://"),"Refusing non-local Docker context")
            run_cmd(log,"Local Docker daemon check",["docker","info","--format","{{.ServerVersion}}"])
            run_cmd(log,"Compose version",["docker","compose","version"])
        if args.postgres:
            demand(os.getuid()!=0,"PostgreSQL isolated runner must be non-root")
            pg=shutil.which("pg_config")
            if pg:
                b=subprocess.check_output([pg,"--bindir"],text=True).strip()
                demand(all((Path(b)/t).is_file() for t in ("initdb","pg_ctl","postgres")),"PostgreSQL server binaries missing")
            else:
                for x in ("initdb","pg_ctl","postgres"):tool(x)
        log.write_text(log.read_text()+"Local preflight only; no account, hosted service or ownership verified.\n")
    elif stage=="setup":
        if n==1 and args.install_deps:
            demand(not os.environ.get("GUIDED_BACKEND_PYTHON"),"Do not install into externally supplied Python")
            if not Path(backend_python()).is_file():
                run_cmd(log,"Create private shared virtual environment",[PYTHON,"-m","venv",STATE/"venv"])
            run_cmd(log,"Install reviewed backend wheel lock",[backend_python(),"-m","pip","install","--only-binary=:all:","--require-hashes","-r",APP/"backend/requirements-dev.lock"])
            run_cmd(log,"Install reviewed frontend lock",["npm","ci","--no-audit","--no-fund"],APP/"frontend")
        if n in (1,3,7,8,9,10):verify_py(log)
        if n in (1,3,7,9,10):verify_node(log)
        if n==2:run_cmd(log,"Initialize or preserve exactly three local repositories",[PYTHON,ROOT/"scripts/bootstrap_repositories.py","--apply"])
    elif stage=="implement":
        if n in (1,3):frontend(log)
        elif n==2:
            run_cmd(log,"Disposable Git PR/release governance exercise (simulation)",[PYTHON,ROOT/"scripts/demo_module02.py","--out",r/"fixtures"/("git-"+uuid.uuid4().hex)])
        elif n==4:
            run_cmd(log,"Validate hosted pipeline script syntax",["bash","-n",APP/"scripts/ci_source.sh"])
            for path in sorted(APP.glob("scripts/ci_*.sh")):run_cmd(log,"Shell syntax "+path.name,["bash","-n",path])
        elif n==5:
            run_cmd(log,"Three local preview overlays with Kubernetes schemas and policy",["bash",GITOPS/"security/check_overlays.sh"],GITOPS)
            run_cmd(log,"Signed fixture promotion, tamper rejection",[PYTHON,ROOT/"scripts/demo_module05_signed_render.py"])
        elif n==6:
            run_cmd(log,"Signed CMP, reconciliation and sync-wave fixture",[PYTHON,ROOT/"scripts/demo_module06_signed_cmp.py",r/"fixtures"/("cmp-"+uuid.uuid4().hex)])
        elif n==7:
            run_cmd(log,"Secure DEV preview policy checks (fictional profile)",["bash",GITOPS/"security/check_module07_preview.sh"],GITOPS)
        elif n==8:
            run_cmd(log,"Migration/integration profile preview (fictional profile)",["bash",GITOPS/"security/check_module08_preview.sh"],GITOPS)
        elif n==9:
            frontend(log)
            run_cmd(log,"Signed assurance and rollback fixtures",[PYTHON,ROOT/"scripts/demo_module09_signed_cmp.py",r/"fixtures"/("assurance-"+uuid.uuid4().hex)])
        elif n==10:
            frontend(log)
            sys.path.insert(0,str(ROOT/"scripts"))
            from incident_drill import catalog,drill
            from build_delivery_backlog import build
            atomic(r/"fixtures"/"tabletop.json",[drill(f) for f in catalog()])
            atomic(r/"fixtures"/"proposed-jira.json",build())
            run_cmd(log,"KPI calculation with empty template (unmeasured values)",[PYTHON,ROOT/"scripts/engineering_kpis.py",ROOT/"docs/module10/KPI-EVENTS-TEMPLATE.csv","--start","2026-01-01T00:00:00Z","--end","2027-01-01T00:00:00Z"])
        if n==3 and args.docker:
            # Unique, runner-owned tags; no ECR images/push, no shared tag replacement.
            tag=uuid.uuid4().hex
            ui=f"studio-analytics-frontend:guided-{tag}"; api=f"studio-analytics-backend:guided-{tag}"
            atomic(r/"fixtures"/"docker-tags.json",{"ui":ui,"api":api,"classification":"local only, retain for review"})
            run_cmd(log,"Build isolated local images",["docker","compose","-p","sia-guided-"+tag[:12],"build","ui","api"],APP,{"UI_IMAGE":ui,"API_IMAGE":api},1800)
    elif stage=="validate":
        if n==1:
            backend(log,"tests/test_pilot.py","tests/test_runtime.py")
            smoke(log,APP/"scripts/smoke_standalone.py",r)
        elif n==2:
            for p in ("test_bootstrap.py","test_bitbucket_audit.py"):local_unit(log,ROOT,p)
            check_source(log,n)
            local_unit(log,APP,"test_release_metadata.py");local_unit(log,GITOPS,"test_gitops_release.py")
        elif n==3:
            backend(log,"tests/test_pilot.py","tests/test_runtime.py")
            local_unit(log,APP,"test_artifact_release.py")
            smoke(log,APP/"scripts/smoke_standalone.py",r)
            if args.docker:
                tags=read(r/"fixtures/docker-tags.json")
                import socket
                with socket.socket() as s: s.bind(("127.0.0.1",0));port=s.getsockname()[1]
                run_cmd(log,"Actual disposable Docker smoke",[PYTHON,APP/"scripts/container_smoke.py","--ui-image",tags["ui"],"--api-image",tags["api"],"--port",port],timeout=300)
        elif n==4:
            local_unit(log,APP,"test_module04_security.py");check_source(log,n)
            backend(log,"tests/test_pilot.py","tests/test_runtime.py")
            frontend(log,False)
        elif n==5:
            local_unit(log,GITOPS,"test_module05.py");local_unit(log,INFRA,"test_eks_sandbox.py")
        elif n==6:
            local_unit(log,GITOPS,"test_module06.py");local_unit(log,INFRA,"test_argocd_scope.py")
            run_cmd(log,"Argo sequencing and negative policy check",["bash",GITOPS/"security/check_argocd_preview.sh"],GITOPS)
        elif n==7:
            backend(log,"tests/test_module07.py");local_unit(log,GITOPS,"test_module07.py")
        elif n==8:
            backend(log,"tests/test_module08.py");local_unit(log,GITOPS,"test_module08.py")
            if args.postgres:run_cmd(log,"Real isolated PostgreSQL (not Aurora)",["bash",APP/"scripts/ci_postgres.sh",backend_python()],APP,timeout=300)
        elif n==9:
            backend(log,"tests");local_unit(log,APP,"test_module09_e2e.py");local_unit(log,GITOPS,"test_module09.py")
            smoke(log,ROOT/"scripts/demo_module09_http.py",r)
            run_cmd(log,"QA/PROD and rollback schema/policy regression",["bash",GITOPS/"security/check_module09_preview.sh"],GITOPS)
        elif n==10:
            run_cmd(log,"All four offline governance/regression suites",["bash",ROOT/"scripts/run_module02_tests.sh"])
            backend(log,"tests")
            run_cmd(log,"Backend Ruff",[backend_python(),"-m","ruff","check","app","tests"],APP/"backend")
            smoke(log,ROOT/"scripts/demo_module10_http.py",r)
            run_cmd(log,"Infrastructure validation script syntax",["bash","-n",INFRA/"scripts/validate_observability.sh"])
            if shutil.which("terraform"):
                run_cmd(log,"Terraform fmt check only (no init/plan/apply)",["terraform","fmt","-check","-recursive"],INFRA/"environments/observability")
    elif stage=="evidence":
        # Evidence is generated by actual commands, and each classification is explicit.
        rows=[]
        with (ROOT/"docs/COVERAGE-MATRIX.csv").open() as f:
            for row in csv.DictReader(f):
                if row["Module"]==f"M{n:02d}":
                    rows.append({"lab":row["Lab"],"scope":"Local module exercise executed; live acceptance not verified",
                                 "expected_external_evidence":row["Expected evidence"],"manual":f"docs/labs/{row['Lab']}.md"})
        atomic(r/"lab-review.json",rows)
        log.write_text("Review per-lab manual, command logs and external checklist. Local results do not authorize release.\n")
    elif stage=="cleanup":
        # Existing application, dependencies, Git repositories, images, evidence and cloud resources intentionally retained.
        log.write_text("No cloud deletion. Disposable subprocesses and demo temp dirs are handled by underlying scripts. Retain local evidence, dependencies and any unique image tags for next module. Follow reviewed manual cleanup after Project 10.\n")
    else: raise Blocked("Unknown stage")

def external_record(n, cp, path):
    """Record a learner/reviewer declaration only. Never grant deployment authorization."""
    data=read(path)
    expected={f"LAB-{i:02d}" for i in spec(n)["labs"]}
    demand(data.get("module")==n and data.get("scope")=="isolated-sandbox","Wrong module or scope")
    demand(data.get("local_checkpoint_sha256")==sha(cp),"Declaration is for a different checkpoint")
    demand(isinstance(data.get("reviewer"),str) and 2<=len(data["reviewer"])<=100,"Enter reviewer name/alias")
    demand(isinstance(data.get("approval_ref"),str) and 2<=len(data["approval_ref"])<=160,"Enter actual change/approval reference")
    items=data.get("labs");demand(isinstance(items,list) and len(items)==len(expected),"Every lab needs a declaration")
    demand(all(isinstance(x,dict) for x in items),"Lab declarations must be objects")
    demand({x.get("lab") for x in items}==expected,"Missing/duplicate lab")
    for item in items:
        demand(item.get("status")=="REVIEWED" and isinstance(item.get("evidence_ref"),str) and 4<=len(item["evidence_ref"])<=240,"All live evidence references must be supplied and reviewed")
    r=cp.parent
    if n>1:
        prev=runpath(n-1,read(active(n-1))["run_id"])/"external-review.json"
        demand(prev.is_file() and read(prev).get("local_checkpoint_sha256")==sha(prev.parent/"checkpoint.json"),"Previous project external declaration missing/stale")
    target=r/"external-review.json"
    demand(not target.exists(),"Review already recorded; restart module for a revised declaration")
    atomic(target,{"classification":"LEARNER_ATTESTED_EXTERNAL_REVIEW_NOT_INDEPENDENTLY_VERIFIED","local_checkpoint_sha256":sha(cp),"recorded_utc":utc(),"declaration":data})
    print("External declaration recorded; NOT an independently verified cloud result or approval to deploy.")
def plan(n):
    s=spec(n)
    print(f"Project {n:02d} — {s['title']} | LAB {s['labs'][0]:02d}–{s['labs'][-1]:02d}")
    print("Purpose:",s["outcome"])
    print("Stages:", " -> ".join(STAGES))
    print("Read:",project(n).relative_to(ROOT)/"README.md")
    print("Cloud/hosted steps are manual and separately gated. No mutation is automated.")
def status():
    for n in range(1,11):
        a=STATE/f"M{n:02d}/active.json"
        if not a.is_file(): print(f"M{n:02d}: NOT_STARTED");continue
        try:
            r=runpath(n,read(a)["run_id"]);w=read(r/"progress.json")
            label="IN_PROGRESS "+",".join(w["done"])
            if (r/"checkpoint.json").is_file():
                chain(n);label="LOCAL_COMPLETE; external review "+("ATTESTED (unverified)" if (r/"external-review.json").is_file() else "PENDING")
            print(f"M{n:02d}: {label}")
        except (Blocked,OSError,KeyError,TypeError): print(f"M{n:02d}: STALE_OR_INVALID; restart and verify")
def execute(n,args):
    previous=chain(n-1)
    a=active(n)
    options={"docker":args.docker,"postgres":args.postgres}
    if a.exists() and not args.restart:
        r=runpath(n,read(a)["run_id"]); w=read(r/"progress.json")
        demand(w.get("predecessor")==previous,"Previous checkpoint changed; use --restart")
        if (r/"checkpoint.json").is_file():
            chain(n)
            if args.record_external:external_record(n,r/"checkpoint.json",Path(args.record_external))
            else:print(f"Project {n:02d} already locally complete; use --restart to create fresh evidence. No action repeated.")
            return
        demand(w["options"]==options,"Resume with original --docker/--postgres options or use --restart")
        demand(w["source_sha256"]==source_hash(),"Source changed mid-session; use --restart after reviewing diff")
    else:
        demand(not args.record_external,"Finish local stages before external declaration")
        rid=uuid.uuid4().hex;r=private_dir(moddir(n)/rid)
        private_dir(r/"fixtures")
        w={"schema":SCHEMA,"module":n,"run_id":rid,"predecessor":previous,"source_sha256":source_hash(),"done":[],"options":options,"started_utc":utc()}
        atomic(r/"progress.json",w);atomic(a,{"run_id":rid})
    if args.stage:
        st=args.stage
        if st in w["done"]: print(f"{st} already passed; no action repeated.");return
        demand(st==STAGES[len(w["done"])],f"Expected next stage: {STAGES[len(w['done'])]}")
        todo=[st]
    else: todo=STAGES[len(w["done"]):]
    for st in todo:
        print(f"Project {n:02d} / {st}",flush=True)
        log=r/f"{st}.log"
        # Append on retry, retaining failed-attempt records.
        demand(not log.is_symlink(),"Refusing symlink stage log")
        log.touch(exist_ok=True)
        try:phase(n,st,log,r,args)
        except Exception:
            w["last_failed_stage"]=st;atomic(r/"progress.json",w);raise
        demand(w["source_sha256"]==source_hash(),"Tracked source changed during stage; review diff and restart")
        w["done"].append(st);w.pop("last_failed_stage",None);atomic(r/"progress.json",w)
    if tuple(w["done"])==STAGES:
        evidence={p.relative_to(r).as_posix():sha(p) for p in r.rglob("*") if p.is_file() and not p.is_symlink() and p.name not in ("progress.json","checkpoint.json","external-review.json")}
        atomic(r/"checkpoint.json",{"schema":SCHEMA,"module":n,"run_id":w["run_id"],"status":"LOCAL_COMPLETE_EXTERNAL_PENDING","predecessor":previous,"source_sha256":w["source_sha256"],"options":options,"completed_utc":utc(),"evidence":evidence})
        print(f"LOCAL_COMPLETE; external acceptance PENDING. Checkpoint SHA256={sha(r/'checkpoint.json')}")
    print(f"Private run evidence: {r.relative_to(ROOT)}")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("module",nargs="?",type=int,choices=range(1,11))
    p.add_argument("--stage",choices=STAGES)
    p.add_argument("--plan",action="store_true");p.add_argument("--status",action="store_true")
    p.add_argument("--restart",action="store_true",help="Start new attempt; retains old evidence, invalidates dependent checkpoints")
    p.add_argument("--install-deps",action="store_true",help="Explicit approved package installation; Project 01 only")
    p.add_argument("--docker",action="store_true",help="Optional local Docker build/smoke; Project 03 only")
    p.add_argument("--postgres",action="store_true",help="Optional real isolated PostgreSQL test; Project 08 only")
    p.add_argument("--record-external",metavar="JSON",help="Record learner declaration after local completion; not verified or deploy approval")
    a=p.parse_args()
    try:
        if a.status:status();return
        demand(a.module is not None,"Specify project 01..10 or --status")
        n=a.module
        demand(not a.install_deps or n==1,"--install-deps only Project 01")
        demand(not a.docker or n==3,"--docker only Project 03")
        demand(not a.postgres or n==8,"--postgres only Project 08")
        demand(not(a.record_external and (a.restart or a.stage or a.plan)),"External declaration is separate from stage execution")
        if a.plan:plan(n);return
        os.umask(0o077)
        with lock():execute(n,a)
    except (Blocked,ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as ex:
        print("BLOCKED:",ex,file=sys.stderr);sys.exit(2)
if __name__=="__main__":main()
