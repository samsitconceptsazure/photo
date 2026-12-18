#!/usr/bin/env bash
# Optional baseline scanner, local sandbox only; never target real customer/production.
set -euo pipefail
port="${1:-13000}"
[[ "$port" =~ ^[0-9]{4,5}$ ]] && (( 10#$port >= 1024 && 10#$port <= 65535 )) || exit 2
zap-baseline.py -t "http://127.0.0.1:$port" -m 1 -r zap-baseline.html
