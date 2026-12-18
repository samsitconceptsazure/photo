#!/usr/bin/env bash
# Dedicated unprivileged validation runner, no AWS/GitOps credentials.
# Rebuilds local test output only; never publishes an image or release.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"; export NEXT_TELEMETRY_DISABLED=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p ci-evidence/e2e
rm -f ci-evidence/e2e/status.txt ci-evidence/e2e/host-e2e.json
python3 -c 'import sys,platform; assert sys.version_info[:2]==(3,12) and platform.machine()=="x86_64" and platform.system()=="Linux"'
node -e 'if(process.versions.node.split(".")[0] !== "22") process.exit(1)'
# Explicit fresh disposable env; no reliance on developers' installed packages.
V="$(mktemp -d)"; trap 'rm -rf "$V"' EXIT
python3 -m venv "$V/venv"
"$V/venv/bin/python" -m pip install --only-binary=:all: --require-hashes -r backend/requirements-dev.lock
"$V/venv/bin/python" -m pip check
(cd frontend && npm ci && npm run build)
python3 scripts/smoke_standalone.py --python "$V/venv/bin/python" --node "$(command -v node)" | tee ci-evidence/e2e/host-smoke.txt
printf 'PASS (loopback host only)\n' > ci-evidence/e2e/status.txt
python3 - <<'PYCODE'
import hashlib,json,os,subprocess
from pathlib import Path
d=Path("ci-evidence/e2e")
head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
assert os.environ.get("BITBUCKET_COMMIT",head)==head, "Commit mismatch"
(d/"host-e2e.json").write_text(json.dumps({"schema_version":1,"scope":"loopback-host","status":"PASS",
    "commit":head,"build":os.environ.get("BITBUCKET_BUILD_NUMBER","local"),
    "log_sha256":hashlib.sha256((d/"host-smoke.txt").read_bytes()).hexdigest()},sort_keys=True)+"\n")
PYCODE
