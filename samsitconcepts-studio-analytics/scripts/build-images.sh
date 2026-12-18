#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-all}" in
  frontend) docker compose build --pull ui ;;
  backend) docker compose build --pull api ;;
  all) docker compose build --pull ui api ;;
  *) echo 'Usage: build-images.sh [frontend|backend|all]' >&2; exit 2 ;;
esac
