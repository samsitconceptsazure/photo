#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/run_module02_tests.sh
for f in samsitconcepts-studio-analytics/scripts/ci_*.sh samsitconcepts-studio-analytics/security/*.sh samsitconcepts-studio-analytics-infra/security/*.sh samsitconcepts-studio-analytics-gitops/security/*.sh; do bash -n "$f"; done
echo "Offline cumulative tests passed. No AWS, registry, hosted pipeline or actual vulnerability scan executed by this script."
