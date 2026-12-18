#!/usr/bin/env bash
# Local dedicated validation-runner cluster; requires PostgreSQL binaries, no Docker/AWS.
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"
P="${1:-$root/.ci-venv/bin/python}"
if command -v pg_config >/dev/null; then export PATH="$(pg_config --bindir):$PATH"; fi
for x in initdb pg_ctl postgres; do command -v "$x" >/dev/null || { echo "BLOCKED: install approved PostgreSQL server binaries on non-root validation runner"; exit 2; }; done
[[ "$(id -u)" != 0 ]] || { echo "BLOCKED: never initialize PostgreSQL as root"; exit 2; }
dir="$(mktemp -d -t m08-pg-XXXXXXXX)"; chmod 700 "$dir"
cleanup() { pg_ctl -D "$dir/data" -m fast -w stop >/dev/null 2>&1 || true; rm -rf "$dir"; }
trap cleanup EXIT
initdb -D "$dir/data" --auth-local=trust --auth-host=scram-sha-256 >/dev/null
pg_ctl -D "$dir/data" -l "$dir/server.log" -o "-c listen_addresses='' -c unix_socket_directories=$dir -p 55432" -w start >/dev/null
mkdir -p ci-evidence/backend
(cd backend && PYTHONPATH="$PWD" "$P" "$root/scripts/ci_postgres.py" "$dir") | tee ci-evidence/backend/postgres-migration.txt
