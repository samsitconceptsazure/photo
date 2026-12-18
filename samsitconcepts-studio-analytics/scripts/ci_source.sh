#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 scripts/security_gate.py source --out "$tmp/source"
mkdir -p ci-evidence/source
cp "$tmp/source/"*.json ci-evidence/source/
