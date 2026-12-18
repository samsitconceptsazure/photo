#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/run_module06_tests.sh
A="$PWD/samsitconcepts-studio-analytics"
(cd "$A/backend" && "${BACKEND_PYTHON:-.venv/bin/python}" -m pytest -q -p no:cacheprovider && "${BACKEND_PYTHON:-.venv/bin/python}" -m ruff check app tests)
(cd "$A/frontend" && npm test && npm run lint && npm run build && npm run typecheck)
(cd samsitconcepts-studio-analytics-infra && bash -n scripts/validate_observability.sh)
echo 'Local host checks only; no hosted CI, Terraform apply or cloud validation.'
