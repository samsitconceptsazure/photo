#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/run_module06_tests.sh
APP="$PWD/samsitconcepts-studio-analytics"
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
echo "Module 07 host tests complete; no AWS/Google/Aurora/Argo validation."
