#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
status=0
# Do not retain raw scanner output (which may contain sensitive source snippets).
for target in modules environments; do
  set +e
  checkov --directory "$target" --framework terraform --quiet --output json --download-external-modules false --skip-path '.*\.terraform/.*' > "$tmp/$target.json" 2>"$tmp/$target.err"
  code=$?
  set -e
  python3 - "$tmp/$target.json" "$target" "$code" <<'PY' || status=1
import json,sys
try:
    data=json.load(open(sys.argv[1])); code=int(sys.argv[3]); rows=data if isinstance(data,list) else [data]
    assert rows
    failed=0
    for x in rows:
        summary=x["summary"]; results=x["results"]; n=summary["failed"]
        assert type(n) is int and n>=0 and type(summary["passed"]) is int
        issues=results.get("failed_checks") or []
        assert isinstance(issues,list) and len(issues)==n
        failed+=n
        print(json.dumps({"target":sys.argv[2],"passed":summary["passed"],"failed":n,"skipped":summary.get("skipped"),"failed_check_ids":[c["check_id"] for c in issues]}))
    sys.exit(0 if code==0 and failed==0 else 1)
except (ValueError,KeyError,TypeError,AssertionError, OSError):
    print("BLOCKED: malformed Checkov evidence or scanner error")
    sys.exit(1)
PY
done
exit "$status"
