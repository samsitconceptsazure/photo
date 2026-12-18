#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../environments/observability"
# Isolated runner required; no AWS credentials, no remote backend, no plan/apply.
terraform fmt -check -recursive
terraform init -backend=false -input=false
terraform validate
