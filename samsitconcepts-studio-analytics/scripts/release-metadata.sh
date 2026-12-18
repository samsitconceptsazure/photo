#!/usr/bin/env bash
# Keep Python as source of truth. No credentials accepted by arguments.
set -euo pipefail
exec python3 "$(dirname "$0")/release_metadata.py" "$@"
