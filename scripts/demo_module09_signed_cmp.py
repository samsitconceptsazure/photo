#!/usr/bin/env python3
"""M09 actual offline signature + assurance integration, all records are FICTIONAL."""
import copy,hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1];G=ROOT/"samsitconcepts-studio-analytics-gitops";A=ROOT/"samsitconcepts-studio-analytics"
sys.path.insert(0,str(G/"scripts"));from argocd_generate import *
from argocd_admin_bundle import render
from render_overlay import fixture
from drift_compare import compare
from prepare_cmp_context import prepare
def run(*args,env=None):
    p=subprocess.run([str(x) for x in args],env=env,capture_output=True,text=True,timeout=90)
    if p.returncode:raise RuntimeError(f"{Path(str(args[0])).name} failed {p.returncode}: {p.stderr[:300]}")
    return p
def blocked(f,label):
    try:f()
    except (ValueError,OSError,KeyError):print("PASS rejection: "+label)
    else:raise AssertionError("Allowed prohibited "+label)
sys.path.insert(0,str(G/"tests"))
from test_module09 import fixture as assurance_fixture
def main(out):
    out.mkdir(parents=True,exist_ok=False)
    out.joinpath("README.txt").write_text("FICTIONAL OFFLINE FIXTURE OUTPUTS, NOT AUTHORIZED TO DEPLOY. No ECR images/cluster/approvals exist.\n")
    with tempfile.TemporaryDirectory(prefix="studio-m06-fixture-") as t:
        tmp=Path(t);trusted=tmp/"trusted";checkout=tmp/"checkout";checkout.mkdir()
        for d in ("base","overlays","runtime_security"):shutil.copytree(G/d,checkout/d)
        tools={k:Path(shutil.which(k) or "") for k in ("kustomize","cosign")}
        prepare(trusted,A,tools["kustomize"],tools["cosign"],sha(tools["kustomize"]),sha(tools["cosign"]))
        print("PASS verified binary build-context assembly (local bytes; no Docker build)")
        # Deliberately alter a checkout script; plugin never imports/executes it.
        (checkout/"scripts").mkdir();(checkout/"scripts/render_overlay.py").write_text("raise RuntimeError('untrusted checkout code')\n")
        r=fixture();r["artifact_mode"]="registry-reference"
        for c,d in [("frontend","1"),("backend","2")]:r["images"][c]={"repository":f"111111111111.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-fixture-{c}","digest":"sha256:"+d*64}
        store=tmp/"store";e=store/"releases"/digest(r);e.mkdir(parents=True);(store/"approvals").mkdir()
        (e/"release.json").write_text(json.dumps(r))
        files={"plan.json","preflight.json","tool-versions.json","source-gates.json","trivy-source.json","container-smoke.json","signing-public.pem"}
        for c in ("frontend","backend"):
            files.update(f"{p}-{c}.{ext}" for p,ext in [("trivy","json"),("sbom","cdx.json"),("build-evidence","json"),("published","json"),("scan","json"),("signature","json")])
        for n in files-{"signing-public.pem"}:(e/n).write_text(json.dumps({"classification":"FICTIONAL TEST DATA, NOT SCAN","file":n}))
        key=tmp/"ephemeral";env={**os.environ,"COSIGN_PASSWORD":"fixture-only-local-temporary"}
        run("cosign","generate-key-pair","--output-key-prefix",key,env=env)
        shutil.copy(tmp/"ephemeral.pub",e/"signing-public.pem")
        (e/"security-envelope.json").write_text(json.dumps({"schema_version":1,"status":"PASS","release":r,"files":{n:sha(e/n) for n in files}},sort_keys=True))
        run("cosign","sign-blob","--yes","--tlog-upload=false","--key",tmp/"ephemeral.key","--output-signature",e/"security-envelope.sig",e/"security-envelope.json",env=env)
        policy={"schema_version":1,"scope":"dedicated-training-sandbox","sandbox_account":"111111111111","ecr_prefix":"studio-analytics-fixture","public_key_sha256":sha(e/"signing-public.pem"),"enabled_environments":list(ENVS)}
        from release_assurance import ROLES
        policy["release_assurance"]={"version":1,"role_members":{role:["fixture-"+role] for role in ROLES}}
        def go(env):return generate(checkout,trusted/"gitops",store,policy,"studio-analytics-"+env)
        for stage in ENVS:
            ref=f"EVIDENCE:build-{r['build_number']}-{sha(e/'security-envelope.json')[:12]}" if stage=="dev" else "EVIDENCE:fictional-"+stage+"-validation"
            lock={"schema_version":1,"environment":stage,"release":r,"change":{"action":"promote","source":{"dev":"app","qa":"dev","prod":"qa"}[stage],"evidence_ref":ref,"previous_revision":None}}
            (checkout/"overlays"/stage/"release-lock.json").write_text(json.dumps(lock))
            if stage!="dev":
                f=store/"approvals"/f"{stage}.json"
                blocked(lambda:go(stage),stage+" missing approval")
                approval={"schema_version":1,"environment":stage,"lock_sha256":digest(lock),"config_sha256":config_fingerprint(trusted/"gitops"),"decision":"APPROVED","change_ticket":"SIA-23","evidence_ref":ref,"upstream_validation":"DEV_SMOKE_PASS" if stage=="qa" else "QA_REGRESSION_PASS","reviewers":["fixture-qa_engineer","fixture-release_manager"]}
                f.write_text(json.dumps(approval))
                bad={**approval,"lock_sha256":"0"*64};f.write_text(json.dumps(bad))
                blocked(lambda:go(stage),stage+" wrong lock hash")
                f.write_text(json.dumps(approval))
                blocked(lambda:go(stage),stage+" missing M09 evidence")
                bundle=store/"assurance"/digest(lock)
                report,auth,_,legacy=assurance_fixture(bundle,lock)
                fp=config_fingerprint(trusted/"gitops")
                report.update(config_sha256=fp,envelope_sha256=sha(e/"security-envelope.json"))
                auth.update(config_sha256=fp,report_sha256=digest(report),change_ticket=approval["change_ticket"])
                (bundle/"report.json").write_text(json.dumps(report))
                (bundle/"authorization.json").write_text(json.dumps(auth))
                go(stage)
                artifact=bundle/"artifacts"/next(iter(report["observations"]))
                artifact=artifact.with_suffix(".txt")
                original=artifact.read_bytes();artifact.write_text("tampered")
                blocked(lambda:go(stage),stage+" assurance evidence tamper")
                artifact.write_bytes(original)
            raw=go(stage);(out/(stage+"-fictional.yaml")).write_text(raw)
            docs=list(yaml.safe_load_all(raw));assert all(c["image"] in [expected_ref(r,k) for k in COMPONENTS] for d in docs if d["kind"] in ("Deployment","Job") for c in d["spec"]["template"]["spec"]["containers"])
            print(f"PASS {stage} actual Cosign verification + Kustomize + hook rendering; {len(docs)} objects, same fictional immutable pair")
        # Selected drift demonstration with actual rendered desired baseline and synthetic live snapshots.
        raw=(out/"dev-fictional.yaml").read_text()
        live=next(d for d in yaml.safe_load_all(raw) if d["kind"]=="Deployment" and d["metadata"]["namespace"]=="ui-dev")
        before=compare(raw,live,"dev","ui");live["metadata"]["annotations"]["studio-analytics/release-version"]="drift-fixture";live["spec"]["replicas"]=3
        during=compare(raw,live,"dev","ui");live["metadata"]["annotations"]["studio-analytics/release-version"]=r["version"];after=compare(raw,live,"dev","ui")
        assert [x["comparison"] for x in (before,during,after)]==["MATCH","DRIFT","MATCH"]
        (out/"drift-simulation.json").write_text(json.dumps({"classification":"synthetic live objects; not an Argo sync", "before":before,"during":during,"after":after},indent=2))
        print("PASS drift comparison and simulated repair; HPA replicas ignored")
        source=checkout/"base/backend/deployment.yaml";original=source.read_bytes();source.write_bytes(original+b"\n# changed")
        blocked(lambda:go("dev"),"checkout config tamper");source.write_bytes(original)
        data=e/"trivy-source.json";orig=data.read_bytes();data.write_bytes(b"changed")
        blocked(lambda:go("dev"),"signed evidence tamper");data.write_bytes(orig)
        print("PASS untrusted checkout scripts not executed")
        admin=out/"admin-fictional"
        render(admin,"https://bitbucket.org/fictional/samsitconcepts-studio-analytics-gitops.git","111111111111.dkr.ecr.us-east-1.amazonaws.com/studio-analytics-fixture-cmp@sha256:"+"f"*64,"fictional-evidence",policy,"fictional-observers","fictional-releasers",list(ENVS))
    print("Ephemeral private key/evidence and working trees deleted; no cloud deployment.")
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Provide fresh output directory")
    main(Path(sys.argv[1]))
