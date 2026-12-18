#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/run_module05_tests.sh
echo 'Module 06 cumulative host tests complete. No hosted deployment.'
