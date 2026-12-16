#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
python3 -m unittest discover -s tests -v
for repo in samsitconcepts-studio-analytics samsitconcepts-studio-analytics-gitops samsitconcepts-studio-analytics-infra; do
  printf '\n=== %s ===\n' "$repo"
  (cd "$repo"; python3 -m unittest discover -s tests -v)
done
printf '\nModule 02 unit checks completed (offline).\n'
