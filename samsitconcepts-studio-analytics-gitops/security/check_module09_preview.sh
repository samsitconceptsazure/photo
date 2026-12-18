#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
PYTHONPATH="scripts:tests" python3 - "$tmp" <<'PY'
from pathlib import Path
from datetime import datetime,timezone,timedelta
from test_module06 import rec,lock
from test_module08 import C
from argocd_generate import build,sequence,apply_assurance
from security_profile import transform
import sys
r=rec(); now=datetime.now(timezone.utc)
a={"window_start":now.strftime("%Y-%m-%dT%H:%M:%SZ"),"window_end":(now+timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")}
for e,action in (("qa","promote"),("prod","promote"),("dev","rollback")):
    raw=sequence(build(Path("."),e,r,"sandbox","committed-lock"),e,r)
    rendered=transform(raw,e,C) if e=="dev" else raw
    (Path(sys.argv[1])/(e+".yaml")).write_text(apply_assurance(rendered,raw,e,r,lock(e,action),a))
PY
for f in "$tmp"/*.yaml; do
  kubeconform -strict -summary -kubernetes-version "${KUBE_SCHEMA_VERSION:-1.32.0}" "$f"
  conftest test --policy security/argocd-policy "$f"
done
