# Module 07 — Workload identity, configuration, Aurora IAM and layered security
## Objective and use case
Studio Analytics is a synthetic photography-studio sales dashboard. An authenticated, allowlisted studio operator can view synthetic orders; unauthenticated users cannot. The API reads authorized configuration and verifies its Aurora IAM connectivity. No actual business data exists in this module; dashboard reads remain synthetic, not backed by Aurora. LAB29 adds migrations and LAB30–32 add real S3, Bedrock and Databricks integrations.

## Modes
- local-demo: previous isolated lab, no authentication or cloud access; **never public**. All checked-in overlays retain this mode.
- aws-secure: opt-in proposed DEV only. Needs independently approved external sandbox EKS, existing sandbox ALB with Google OIDC, Aurora, Secrets Manager/SSM and controlled egress. This module does not deploy Google, ALB, network or Aurora resources. No QA/PROD enablement; PROD elsewhere is a simulation, not the reference production.

## Four labs and sequence
1. LAB25: workload role, Pod Identity association, provider/source guards and identity test.
2. LAB26: secret AWSCURRENT authorization allowlist, SSM SecureString runtime references, cache and KMS scope.
3. LAB27: DBA role provisioning and IAM token per physical connection, verify-full TLS, pool, read-only probe.
4. LAB28: ALB OIDC signed assertion checks and UI forwarding; private API, restricted network policy and fail-closed deployment/smoke.

Read [operator runbook](OPERATOR-RUNBOOK.md), [test scenarios](TEST-SCENARIOS.csv), [cost and cleanup](COST-CLEANUP.md), [references](REFERENCES.md) and [evidence](../../evidence/module07/VALIDATION.md). The configuration tree is baked into an independently reviewed CMP image, not interpreted from arbitrary checkout changes. Previously signed releases and governance controls remain in place.

## Reproduce local verification
At capstone root: bash scripts/run_module07_tests.sh (Linux amd64, Python 3.12 and Node 22; requires dependency repositories/cache). In GitOps repo: bash security/check_module07_preview.sh (checksum-verified Kustomize, Kubeconform, Conftest; schema access required). In workload-identity: terraform init, terraform fmt -check -recursive, terraform validate, terraform test (mock provider fixtures; no AWS calls). Perform actual plan/apply only after separate approval. The older hash-locked release, scan and signed artifacts process remains mandatory.
