#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
command -v kustomize >/dev/null || { echo 'Install checksum-verified Kustomize first'; exit 2; }
python3 -c 'import yaml; assert yaml.__version__ == "6.0.3", "Install approved requirements-render.lock"'
bash scripts/run_module04_tests.sh
echo 'Actual Kustomize render and offline promotion tests complete. No cluster deployment.'
