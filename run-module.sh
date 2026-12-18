#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "${GUIDED_RUNNER_PYTHON:-python3}" "$ROOT/scripts/guided/runner.py" "$@"
