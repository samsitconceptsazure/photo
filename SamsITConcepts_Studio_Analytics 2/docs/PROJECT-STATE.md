# Master project state
Release: milestone 02 repository and source control, 2026-12-17.

| Module | Labs | Status | Exit gate |
|---|---|---|---|
| 01 Architecture/foundation | 01–04 | Starter delivered; learner approvals and discovery outstanding | accepted diagram, sandbox ownership, role review |
| 02 Source control | 05–08 | Local governance verified; hosted settings and approvals pending | 3 private repos, protected branches, PR and metadata |
| 03 Containerization | 09–11 | Planned; initial Docker source only | locked dependencies, tested images, immutable ECR |
| 04 CI and DevSecOps | 12–15 | Planned | gates enforce fail-closed; OIDC push |
| 05 Kubernetes | 16–20 | Planned | digest promotion, private API, manifests and probes |
| 06 GitOps | 21–24 | Planned | Argo, approvals and reconciliation |
| 07 Identity/security | 25–28 | Planned | workload permissions and negative tests |
| 08 Data/integrations | 29–32 | Planned | migrations, actual service validation |
| 09 Production readiness | 33–36 | Planned | 25-case evidence and recovery |
| 10 Operations/handover | 37–40 | Planned | alerting, 40 faults, Jira/Excel, IaC, handover |

Phase 01 backend tests, npm ci, TypeScript, Next.js production build and local HTTP smoke tests passed. Browser visual testing was blocked by missing executable. Docker and cloud tests were not run. These are local checks only. Do not infer deployment, SSO, CI, database or cloud integration works. Later phases may advance prerequisite infrastructure before publishing images or creating workloads; dependencies are explicit in the matrix.

Pending inputs: sandbox AWS account/profile and allowed spend; training domain and ownership; Bitbucket workspace/repo access, CI plan and merge-check entitlement; Google OAuth client and callback; Databricks workspace/SQL and serving entitlements; model access, signing and notification policy; RTO/RPO. Confirm before provisioning. Never paste secrets into chat.

Project statuses: Planned / Implemented and locally verified / Implemented but requires cloud validation / Simulated / Requires external configuration / Blocked / Not implemented. Lab completion requires its own evidence.

Module 02 includes independent repository initialization, proposed branch policies, PR pipelines, tag-based release metadata, digest lock governance, offline promotion and rollback, and a simulated read-only Bitbucket audit. See evidence/module02/VALIDATION-SUMMARY.md. No actual Bitbucket pipeline, registry publication, Argo CD reconciliation, live deployment or release approval was verified.
