# LAB 11 — Amazon ECR secure artifact management
Module 03 · INF-11 · EP-03 / US-011 / TASK-011 (proposed)

## Objective and business scenario
Provision dedicated private immutable ECR frontend/backend repositories with encryption, scan-on-push, safe lifecycle policy and least-privilege identity policies. Produce an auditable release pair from approved Git tag, not rebuilt separately per environment. Retain tagged releases needed for rollback; GitOps locks reference manifest SHA-256 digests.

![Artifact publication](../diagrams/m03-ecr.png)

## Prerequisites
LAB05–10; named short-lived AWS sandbox profile, approved us-east-1 account, budget, owner, prefix, registry scanning ownership, permissions to provision ECR and scoped IAM policies, Terraform 1.12.2+, Docker amd64 build, Python3.12. Approve base digests and PR/release IDs. Never use production. For actual AWS and Docker procedure follow [ECR runbook](../module03/ECR-RUNBOOK.md) in order, including account and ownership discovery, console verification, Terraform plan/apply, exact command publication, registry scan review, GitOps handoff and cleanup. [Cost calculation](../module03/COST-AND-CLEANUP.md).

## Implementation
Infra modules/ecr and environments/artifacts: 2 repo resources, 2 lifecycle policies, 2 IAM policies; version/provider lock; account allowlist; region checked; no forced deletion, no role attachment; separate pull identity. Optional approved KMS key; default AES256. 14-day untagged retention only, preserve tagged releases. No registry-level settings changed. Terraform tests for mock plan, security settings, account/prefix/region/retention validation. Application scripts/publish_release.py dry run by default; explicit account match and sandbox confirmation, real source tag verification, tracked-source archive, pinned base, smoke exact built pair, immutable push, digest comparison, basic scan gate, output schema-v1 release.json/release.env. GitOps uses Module 02 validator unchanged. No direct EKS access or actual Argo sync.

## Guided execution overview
1. AWS console/CLI inspect account, region, existing resources and registry scan mode. Stop on mismatch.
2. In infra environments/artifacts copy example variables, inspect local state placement; terraform init/fmt/validate/test, then plan. Approve exact six resources. Apply only owned sandbox.
3. ECR console confirm private repos, encryption, immutability, lifecycle, scan on push. IAM admins attach publisher policy to approved CI training or human short-lived role; pull policy to separate pull role only. Actual Bitbucket OIDC LAB13.
4. Prepare clean approved source tag with VERSION; set approved base image digests; run plan-only publish script. Review plan, run --execute --confirm-sandbox matching account only after approval.
5. Inspect actual both digest records and scan reports. If one push succeeds and another fails, stop and preserve evidence; don't overwrite or delete release tags. Scan high/critical, unsupported or timeout → no release.json. Remediate and create next approved version.
6. With evidence-approved release record, propose DEV GitOps lock via LAB08; QA and PROD simulation copy same pair. Capture Git history. Do not deploy to Kubernetes; that is later.

## Validation
| ID | Scenario | Expected result |
|---|---|---|
| 11-P1 | terraform fmt, init, validate and mock tests | no cloud calls; pass before real plan |
| 11-P2 | sandbox apply | two private repos, strict immutable, encrypted, scan config, untagged retention |
| 11-P3 | publish approved tag | two actual registry digests agree with docker push; both scan summaries |
| 11-P4 | pull by digest with pull role | both fetch successfully |
| 11-P5 | validate release via GitOps PR | same pair; no rebuild/deploy |
| 11-N1 | wrong account/profile/region/prefix | blocked before publication/plan |
| 11-N2 | mutable tag or missing registry filter | publisher blocks |
| 11-N3 | existing tag or different manifest overwrite attempt on disposable tag | block; actual ECR immutable denies |
| 11-N4 | incomplete, missing, unsupported scan, high/critical | no release record |
| 11-N5 | fake simulation digest or wrong digest | contract rejects; push mismatch stops |
| 11-N6 | pull-only role push or out-of-scope repo | AccessDenied (admin-approved safe test) |
| 11-N7 | lifecycle preview | tagged versions never selected; actual untagged age preview |
| 11-N8 | nonempty repository deletion | Terraform force_delete false; review, do not destroy test against active repos |

## Acceptance criteria
Actual plan and owned account verification, immutable/private encryption and scans visible, scoped roles verified, deployable artifacts built once, actual ECR manifest digest verified, scan complete with zero HIGH/CRITICAL under basic OS policy, release record accepted by GitOps validator, tagged rollback candidates retained. Basic scan is not full supply-chain attestation; LAB12–15 still required. 
## Definition of Done
Local contract tests pass; run provider validation/mocks and live sandbox steps, capture redacted plan/apply outputs, effective IAM, repository settings, lifecycle preview, scan findings, immutable denial, release.json plus PR proof, reviewer sign-off. No real AWS provisioning in delivered package. Do not mark live DoD until verified. Cleanup reference runbook exact state scope, no forced deletion; record retained artifact storage cost. 
