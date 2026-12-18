#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/run_module08_tests.sh
G="$PWD/samsitconcepts-studio-analytics-gitops"
(cd "$G" && bash security/check_module09_preview.sh)
echo 'All configured local gates passed. No live release authorization.'
