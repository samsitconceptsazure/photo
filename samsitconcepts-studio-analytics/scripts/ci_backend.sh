#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"; mkdir -p ci-evidence/backend
python3 -c 'import sys,platform; assert sys.version_info[:2]==(3,12) and platform.machine()=="x86_64" and platform.system()=="Linux"'
python3 -m venv .ci-venv
P="$ROOT/.ci-venv/bin/python"
cd backend
"$P" -m pip install --only-binary=:all: --require-hashes -r requirements-dev.lock
"$P" -m pip check
"$P" -m ruff check app tests
"$P" -m pytest -q --junitxml="$ROOT/ci-evidence/backend/junit.xml"
# Dependency-free line execution report; explicitly not branch coverage.
PYTHONPATH="$PWD" "$P" "$ROOT/scripts/line_coverage.py" "$ROOT/ci-evidence/backend/line-coverage.json"
bash "$ROOT/scripts/ci_postgres.sh" "$P"
printf 'PASS\n' > "$ROOT/ci-evidence/backend/status.txt"
