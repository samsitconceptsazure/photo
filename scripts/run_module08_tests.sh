#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/run_module07_tests.sh
G="$PWD/samsitconcepts-studio-analytics-gitops"
A="$PWD/samsitconcepts-studio-analytics"
(cd "$G" && bash security/check_module08_preview.sh)
(cd "$A" && bash scripts/ci_postgres.sh "$A/backend/.venv/bin/python")
