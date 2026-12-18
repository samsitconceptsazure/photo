#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
PYTHONPATH="scripts:tests" python3 - <<'PY' > "$tmp/m08.yaml"
from test_module08 import C
from test_module06 import rec
from argocd_generate import sequence, build
from security_profile import transform, validate_profile
from pathlib import Path
r=rec()
print(transform(sequence(build(Path("."),"dev",r,"sandbox","committed-lock"),"dev",r),"dev",validate_profile(C,"dev",C["account"])))
PY
kubeconform -strict -summary -kubernetes-version "${KUBE_SCHEMA_VERSION:-1.32.0}" "$tmp/m08.yaml"
conftest test --policy security/argocd-policy "$tmp/m08.yaml"
