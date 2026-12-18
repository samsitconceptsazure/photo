#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
# Fixtures only: not executable releases. Exercise final sequencing with actual Kustomize.
python3 - "$tmp" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0,"scripts")
from argocd_generate import sequence,ENVS
from render_overlay import fixture,build
for env in ENVS:
    r=fixture()
    raw=build(Path("."),env,r,"sandbox","fixture-uninitialized")
    (Path(sys.argv[1])/f"{env}.yaml").write_text(sequence(raw,env,r))
PY
for env in dev qa prod; do
  kubeconform -strict -summary -kubernetes-version "${KUBE_SCHEMA_VERSION:-1.32.0}" "$tmp/$env.yaml"
  conftest test --policy security/argocd-policy "$tmp/$env.yaml"
done
python3 - "$tmp" <<'PYNEG'
import sys,yaml
from pathlib import Path
p=Path(sys.argv[1])
job=next(o for o in yaml.safe_load_all((p/"dev.yaml").read_text()) if o["kind"]=="Job")
job["spec"]["template"]["spec"]["containers"][0]["image"]="fictional:latest"
job["spec"]["template"]["spec"]["automountServiceAccountToken"]=True
(p/"invalid.yaml").write_text(yaml.safe_dump(job))
PYNEG
set +e
conftest test --policy security/argocd-policy "$tmp/invalid.yaml"
code=$?
set -e
[[ "$code" == 1 ]] || { echo 'Expected negative policy fixture rejection'; exit 1; }
echo 'Fictional sequencing preview and negative policy fixture passed; not deployed'
