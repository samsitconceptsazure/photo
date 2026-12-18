#!/usr/bin/env bash
set -euo pipefail
for tool in git python3 node npm docker aws kubectl helm kustomize argocd terraform; do
 if command -v "$tool" >/dev/null 2>&1; then printf 'AVAILABLE  %s\n' "$tool"; else printf 'MISSING    %s\n' "$tool"; fi
done
printf '\nMissing cloud tools are expected for local pilot. No resources modified.\n'
