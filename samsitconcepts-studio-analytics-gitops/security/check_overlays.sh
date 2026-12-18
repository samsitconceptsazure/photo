#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
# Schema target is a reference training version; replace with approved target version.
version="${KUBE_SCHEMA_VERSION:-1.32.0}"
for env in dev qa prod; do
  python3 scripts/render_overlay.py --env "$env" --out "$tmp/$env.yaml"
  kubeconform -strict -summary -kubernetes-version "$version" "$tmp/$env.yaml"
  conftest test --policy security/policy "$tmp/$env.yaml"
done
echo 'All three preview overlays passed. No deployment performed.'
