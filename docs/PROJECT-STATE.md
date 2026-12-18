# Master project state
Release: milestone 10 Observability, incident management, agile delivery and operational handover, 2026-12-17.

| Module | Labs | Status | Exit gate |
|---|---|---|---|
| 01 Architecture/foundation | 01–04 | Starter delivered; learner approvals and discovery outstanding | accepted diagram, sandbox ownership, role review |
| 02 Source control | 05–08 | Local governance verified; hosted settings and approvals pending | 3 private repos, protected branches, PR and metadata |
| 03 Containerization | 09–11 | Container/ECR code; host and policy tests validated; Docker, Terraform provider and AWS pending | locked dependencies, tested images, immutable ECR |
| 04 CI and DevSecOps | 12–15 | Implemented; local gates tested, hosted AWS/CI pending | gates enforce fail-closed; OIDC push |
| 05 Kubernetes | 16–20 | Implemented; local rendering, schema and policy verified; live EKS pending | digest promotion, private API, manifests and probes |
| 06 GitOps | 21–24 | Implemented locally; hosted Argo/EKS operation pending | Argo, approvals and reconciliation |
| 07 Identity/security | 25–28 | Local implementation and partial verification; sandbox/cloud validation pending | workload permissions and negative tests |
| 08 Data/integrations | 29–32 | Local implementation and partial verification; PostgreSQL/AWS/Databricks live gates pending | migrations, actual service validation |
| 09 Production readiness | 33–36 | Local implementation and partial verification; secure QA/PROD and live gates pending | 25-case evidence and recovery |
| 10 Operations/handover | 37–40 | Curriculum delivered; partial local checks; actual live acceptance pending | verified monitoring, alerting, 40 faults, Jira/Excel, protected IaC, signed handover |

Phase 01 backend tests, npm ci, TypeScript, Next.js production build and local HTTP smoke tests passed. Browser visual testing was blocked by missing executable. Docker and cloud tests were not run. These are local checks only. Do not infer deployment, SSO, CI, database or cloud integration works. Later phases may advance prerequisite infrastructure before publishing images or creating workloads; dependencies are explicit in the matrix.

Pending inputs: sandbox AWS account/profile and allowed spend; training domain and ownership; Bitbucket workspace/repo access, CI plan and merge-check entitlement; Google OAuth client and callback; Databricks workspace/SQL and serving entitlements; model access, signing and notification policy; RTO/RPO. Confirm before provisioning. Never paste secrets into chat.

Project statuses: Planned / Implemented and locally verified / Implemented but requires cloud validation / Simulated / Requires external configuration / Blocked / Not implemented. Lab completion requires its own evidence.

Module 02 includes independent repository initialization, proposed branch policies, PR pipelines, tag-based release metadata, digest lock governance, offline promotion and rollback, and a simulated read-only Bitbucket audit. See evidence/module02/VALIDATION-SUMMARY.md. No actual Bitbucket pipeline, registry publication, Argo CD reconciliation, live deployment or release approval was verified.

Module 03 adds independent multi-stage Docker builds, exact npm and Linux amd64 Python 3.12 wheel locks, non-root runtime/user settings, private Compose API, standalone probes, ECR Terraform and release publication guardrails. Local host tests, actual dependency lock install, and synthetic policy fixtures pass; Docker is unavailable and Terraform provider socket denied. Actual AWS apply/push, scans, and hosted Bitbucket approvals remain pending. See evidence/module03/VALIDATION-SUMMARY.md. M03 does not implement OIDC, full DevSecOps, Kubernetes or Argo CD.

## Module 04 update
LAB12–15 implementations added to the same three repos. Security scanners, separate OIDC Terraform root, CI workflow and signed DEV proposal; Module 01–03 functions retained. See Module 04 evidence for actual local checks and pending external gates. At M04, LAB16–40 remained planned (historical). No real AWS, Bitbucket or EKS deployments performed.

## Module 05 update
LAB16–20 implementation and five lab manuals delivered. 164 cumulative host tests, 61 schema-valid objects and 610 policy evaluations passed. Live AWS and hosted checks remain pending; At M05, LAB21–40 were planned (historical). See evidence/module05/VALIDATION.md.

## Module 06 update
LAB21–24 code/manuals delivered, 205 cumulative tests; 6 reference Argo CRD schema-valid objects and 83 Kubernetes built-in schema-valid resources; local signed fixture and 488 sequencing policy evaluations. LAB25–40 planned. Real Argo, hosted CI, ECR and EKS remain pending. See evidence/module06/VALIDATION.md.

## Module 07 update
Four labs added without recreating repositories. Opt-in DEV secure profile, separate IAM Pod Identity Terraform root, scoped SM/SSM/RDS permissions, ALB signed assertion validation and application authorization, IAM token/CA and connection pooling, runtime checks and secure CMP transforms. All profile files shipped disabled. External prerequisites, internal TLS, provider validation and actual cloud tests are open. See evidence/module07/VALIDATION.md.

## Module 08 update
LAB29–32: two additive Alembic migrations, mandatory isolated PostgreSQL gate, distinct migration role and PreSync hook, protected read-only aggregate, exact scoped S3/Bedrock and independent Databricks SQL/AI OAuth, synthetic catalog setup, opt-in operator probes. Local SQLite migrations and mocked SDK/HTTP tests pass; real PostgreSQL, AWS provider, Checkov, AWS/Databricks and hosted release validation remain open. All shipped profiles disabled. See evidence/module08/VALIDATION.md.


## Module 09 update
LAB33–36 delivered: host E2E CI stage with commit/build/log hash gate before release, 25 mandatory QA validation scenarios, strict independently curated release evidence with seven distinct reviewer roles and release-window PreSync checkpoint, read-only revision/digest/rollout/HTTP verification, metrics decision support and previous-ancestor application rollback plan with no migration on strict rollback. Actual cloud qualification, hosted approval identities, secure QA/PROD configuration, controlled full-sync operator, live release and recovery measurement remain pending. See evidence/module09/VALIDATION.md.

## Module 10 update
LAB37–40 delivered: opt-in bounded EMF telemetry and correlation verified on real loopback, 40 potential incident playbooks/tabletop outputs, 170-item planning workbook with seven KPI drivers, scoped monitoring Terraform root and protected state/plan workflow, operational handover. 40/40 lab manuals exist. Cloud provider schema validation was blocked; no cloud changes, actual alert receipt, Jira import, actual KPI or signoff. See evidence/module10/VALIDATION.md.
