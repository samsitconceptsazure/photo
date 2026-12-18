#!/usr/bin/env bash
# Host-only validation on Linux amd64 / Python 3.12 and Node 22. No Docker or AWS.
set -euo pipefail
cd "$(dirname "$0")/.."
export NEXT_TELEMETRY_DISABLED=1 PYTHONDONTWRITEBYTECODE=1
python3 -c 'import platform,sys; assert sys.version_info[:2]==(3,12) and platform.system()=="Linux" and platform.machine()=="x86_64", "Use Linux amd64/Python 3.12 for backend wheel locks"'
node -e 'if (process.versions.node.split(".")[0] !== "22") process.exit(1)'
APP="$PWD/samsitconcepts-studio-analytics"
bash scripts/run_module02_tests.sh
(
  cd "$APP/backend"
  python3 -m venv .venv
  .venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements-dev.lock
  .venv/bin/python -m pip check
  .venv/bin/python -m ruff check app tests
  .venv/bin/python -m pytest -q
)
(
  cd "$APP/frontend"
  npm ci
  npm run lint
  npm test
  npm run build
  npm run typecheck
)
python3 "$APP/scripts/smoke_standalone.py" --python "$APP/backend/.venv/bin/python" --node "$(command -v node)"
printf '\nHost validation complete; Docker, Terraform provider and AWS require separate execution.\n'
