# SamsITConcepts Studio Analytics
## Enterprise AWS CI/CD and GitOps capstone — guided 10-project edition

**Start here:** [Guided implementation master guide](GUIDED-IMPLEMENTATION.md) · [10 projects / 40 embedded labs](docs/GUIDED-COVERAGE-TRACKER.csv). Run `./run-module.sh 01 --plan` then the guided local sequence. Original milestone 10 material is retained below.
**Status:** Foundation, source-control governance, container/ECR, CI/DevSecOps, Kubernetes configuration, Argo CD, opt-in DEV identity/security data integration and release assurance implementation, all 40 lab manuals delivered; implementation and verification are partial for live services. No cloud, Bitbucket, Google or Databricks resources have been created. PROD means isolated production simulation, never Studio Intelligence production.

1. Read [Project blueprint](docs/PROJECT-BLUEPRINT.md), [architecture](docs/ARCHITECTURE.md) and [cost estimate](docs/COST-ESTIMATION.md).
2. Review [source audit](docs/SOURCE-AUDIT.md), [40-lab roadmap](docs/COVERAGE-MATRIX.csv), and [project state](docs/PROJECT-STATE.md).
3. Follow [Module 01–10 lab manuals](docs/labs/README.md) in order.
4. Follow [QUICKSTART.md](QUICKSTART.md) to start the local application starter. It exposes health, release and a synthetic dashboard, not authenticated enterprise features.
5. Run Module 02 local tests and offline demonstration; complete the [Bitbucket setup](docs/module02/BITBUCKET-SETUP.md) and [external evidence checklist](docs/module02/EXTERNAL-EVIDENCE-CHECKLIST.md) in your sandbox before declaring hosted governance complete. Continue with LAB09–11; follow the [container lifecycle](docs/module03/CONTAINER-LIFECYCLE.md), [ECR runbook](docs/module03/ECR-RUNBOOK.md) and [external evidence checklist](docs/module03/EXTERNAL-EVIDENCE-CHECKLIST.md). Real Docker, Terraform provider and AWS validation pending. Continue to extend these repositories in Module 04.

### Independent repositories
- samsitconcepts-studio-analytics: application, tests and source CI.
- samsitconcepts-studio-analytics-gitops: Kubernetes desired state; only Argo CD reconciles workloads.
- samsitconcepts-studio-analytics-infra: approved Terraform changes and state (no live infrastructure yet).

All identifiers are proposed examples. Do not put credentials or downloaded inventory into Git. Use private repositories and a separate sandbox AWS account.

## Module 04 — Continuous Integration and DevSecOps (LAB12–15)
Prior extension. Read [Module 04 lab index](docs/module04/README.md), then LAB12–15 and evidence. Existing Module 03 manual publication remains supported as legacy training; secure CI uses `--secure`, separate sandbox role and signed evidence before DEV PR. Hosted operation requires explicit external configuration. No cloud services have been provisioned by this ZIP.

## Module 05 — Kubernetes Deployment and Configuration Management (LAB16–20)
Start with [Module 05 guide](docs/module05/README.md), [lab manuals](docs/labs/README.md), and [validation evidence](evidence/module05/VALIDATION.md). This milestone delivers digest-locked rendering, private workloads, reliability controls and environment isolation. Actual AWS/EKS, hosted CI and Argo deployment remain pending. Preview manifests must never be applied.

## Module 06 — Argo CD and GitOps Continuous Deployment
Read [Module 06 guide](docs/module06/README.md), [operator runbook](docs/module06/OPERATOR-RUNBOOK.md) and [validation](evidence/module06/VALIDATION.md). Trusted CMP and sandbox administration files, drift comparison, approval controls and sync hooks. No live Argo installation. Shipped locks are empty; fixture output must not be applied. Actual database migrations are LAB29.

## Module 07 — Pod Identity, Secrets, Aurora IAM and Application Security (LAB25–28)
Read [Module 07 guide](docs/module07/README.md), [operator runbook](docs/module07/OPERATOR-RUNBOOK.md) and [validation](evidence/module07/VALIDATION.md). The secure DEV profile is off by default; it requires approved sandbox AWS, Google OIDC ALB and Aurora configuration, new signed M07 artifact pair and reviewed trusted CMP rebuild. No actual cloud deployment, no production readiness claim. Internal TLS remains a required external improvement before real/public data. The 40-lab coverage tracker now covers 28 labs in implementation material; live gates remain separate.

## Module 08 — Database migrations and application integrations (LAB29–32)
Read [Module 08 guide](docs/module08/README.md), [operator runbook](docs/module08/OPERATOR-RUNBOOK.md), [test scenarios](docs/module08/TEST-SCENARIOS.csv) and [validation](evidence/module08/VALIDATION.md). Cumulative material covers 32 labs. Existing local-demo remains default. New secure DEV application integration profile uses distinct migration role/SA, verified release metadata before PreSync, forward-only Alembic revisions, scoped S3, Bedrock and two Databricks OAuth integrations. Paid probes operator-only, no default cloud creation. Live gates, actual PostgreSQL CI prerequisite, scanner and Terraform provider verification pending. No production data or public inference.


## Module 09 — Testing, release management and production readiness (LAB33–36)
Start with [Module 09 guide](docs/module09/README.md), [runbook](docs/module09/OPERATOR-RUNBOOK.md), [25-case test matrix](docs/module09/TEST-SCENARIOS.csv), [recovery runbook](docs/module09/RECOVERY-RUNBOOK.md) and [validation](evidence/module09/VALIDATION.md). M09 strict live CMP entrypoint requires independent evidence and approved window for QA/PROD and DEV rollback. Secure QA/PROD profiles remain unconfigured; only local/fictional demonstrations passed. At M09, 36 labs had implementation material; see final M10 update below.

## Module 10 — Observability, Incident Management, Agile Delivery and Operational Handover
Start with [Module 10 guide](docs/module10/README.md), [40-lab coverage](docs/COVERAGE-MATRIX.csv), [handover](docs/OPERATIONAL-HANDOVER.md), [Jira mapping](docs/JIRA.csv), [tracker workbook](docs/DELIVERY-TRACKER.xlsx) and [validation](evidence/module10/VALIDATION.md). All 40 labs now have manuals (100% curriculum coverage); real cloud acceptance is incomplete. Use same three repositories, do not reinitialize. New monitoring profile is disabled, actual Terraform plan/apply, APM, notifications, Jira, secure QA/PROD and operational acceptance pending.
