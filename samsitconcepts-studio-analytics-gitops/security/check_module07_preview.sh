#!/usr/bin/env bash
# Fictional inputs, never apply generated YAML.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
PYTHONPATH="scripts:tests" python3 - <<'PY' > "$tmp/secure.yaml"
from test_module07 import P
from test_module06 import rec
from argocd_generate import sequence,build
from security_profile import transform,validate_profile
from pathlib import Path
r=rec()
print(transform(sequence(build(Path("."),"dev",r,"sandbox","committed-lock"),"dev",r),"dev",validate_profile(P,"dev",P["account"])))
PY
kubeconform -strict -summary -kubernetes-version "${KUBE_SCHEMA_VERSION:-1.32.0}" "$tmp/secure.yaml"
conftest test --policy security/argocd-policy "$tmp/secure.yaml"
echo "Secure DEV fictional manifest schema/policy passed; no cloud deployment."
