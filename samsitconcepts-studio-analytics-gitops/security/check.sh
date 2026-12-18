#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Preserve original Module 04 fixtures, then validate actual Module 05 preview overlays.
kubeconform -strict -summary -kubernetes-version 1.32.0 security/fixtures/valid.yaml
conftest test --policy security/policy security/fixtures/valid.yaml
# Test expected policy failure; code 1 is policy violation, other codes are errors.
set +e
conftest test --policy security/policy security/fixtures/invalid.yaml
code=$?
set -e
[[ "$code" == 1 ]] || { echo "Negative policy test did not return expected code"; exit 1; }
echo "Fixture gate passed; no Kubernetes deployment"
bash security/check_overlays.sh
