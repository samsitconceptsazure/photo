# LAB 26 — Secrets and Runtime Configuration
**Epic EP-07 / US-026 / TASK-026.** Role: Security/DevOps. Approximate learner time: 2 hours.

## Scenario
User authorization allowlist and Aurora config must not travel in an image or Git. Use Secrets Manager AWSCURRENT for the allowlist and SSM SecureString for runtime config references. Example fields and secure CLI/console procedures are in [runbook](../module07/OPERATOR-RUNBOOK.md) section 1. The public Google OAuth client ID is a config reference; OAuth secret remains in edge admin custody. Databricks credential handling is a LAB31/32 decision.

## Procedure
1. Confirm the dedicated secret/parameter path and review key policy; store protected JSON via console or a short-lived file. Confirm exact ARN and type without fetching values into console logs. Standard vs advanced parameter charges reviewed.
2. Approve role policy; use runtime retrieval from the authorized backend only. Configure reviewed references in GitOps, not values; no plaintext Kubernetes Secret. Verify cache refresh behavior and SDK timeout.
3. Run backend pytest -k 'secret or ssm or cache' for positive exact secret/parameter checks, duplicate field rejection, wrong ARN, DB reference tampering, refresh failure.
4. After secure rollout, live positive is readiness and authorized browser dashboard; live negative: unauthorized access to a dedicated second dummy resource denied via simulation/live permitted test; modify allowlist using authorized admin and wait cache window, verify access revoked. Do not print retrieved values. Confirm CloudTrail management events where configured; check logs have no secrets. No actual CloudTrail configuration done by this module.
## Acceptance criteria
Only exact read API and approved resource; encryption and KMS boundaries; no stale value on failed refresh; correct config and strict DB reference; revoked users denied after cache window; pipeline logs and artifact absence of secret values.
## Definition of Done
Tests pass; secure runtime cloud access, rotation/revocation and audit evidence sanitized; policy review signed; no leaked values. Without cloud, mark pending.
