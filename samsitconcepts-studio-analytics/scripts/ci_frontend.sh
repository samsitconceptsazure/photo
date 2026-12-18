#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"; mkdir -p ci-evidence/frontend
export NEXT_TELEMETRY_DISABLED=1
node -e 'if(process.versions.node.split(".")[0] !== "22") process.exit(1)'
cd frontend
npm ci
npm run lint
npm test
npm run build
npm run typecheck
printf 'PASS\n' > "$ROOT/ci-evidence/frontend/status.txt"
