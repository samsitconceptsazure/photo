# Module 08 — Database migrations and application integrations

## Scenario
Studio Analytics serves a synthetic photography-studio dashboard. This milestone adds independent, restricted integrations: Aurora schema expansion and a read-only synthetic aggregate, versioned S3 upload/download, Bedrock synthetic text inference, Databricks SQL Warehouse synthetic Silver/Gold count validation, and a distinct Databricks model-serving chat invocation. No real dpf_reporting dataset is used; a disposable Unity Catalog catalog is required. No automatic provider routing, provider failover or real customer records.

## Modes and controls
- All shipped runtime profiles remain disabled, preserving the existing local-demo behavior.
- Module 07 secure DEV remains the only live-style sandbox mode; M08 is an optional reviewed section of the same exact trusted configuration. QA and PROD simulated environments retain existing behavior.
- Dedicated migration service account and role use only rds-db:connect to studio_analytics_migrate. Runtime API role retains existing access with optional exact S3/Bedrock/secret rights. Database user has SELECT only on the synthetic table. Bitbucket never deploys directly to Kubernetes.
- The immutable backend image carries migrations. PreSync replaces metadata-only check only when reviewed M08 migration enabled; separate platform prerequisites must already exist. Migration job verifies build metadata before any DB operation.
- Paid service calls are operator-only in the private API pod, not triggered by unauthenticated requests, user page loads, liveness, readiness or automated smoke. One bounded synthetic invocation per explicit operation; per-instance in-memory cooldown does not impose a distributed limit or persist between CLI invocations. External budgets, quotas and rate limits required before general access. AI results are validated and returned by adapter; CLI logs only sanitized proof, not text.
- Read-only Aurora aggregate is exposed through protected private FastAPI and Next.js server route /api/aurora; legacy dashboard remains synthetic unchanged. Internal TLS is still an external gate from M07.

## Files and labs
- LAB29 — app/backend/app/migrate.py, app/backend/app/migrations, infra/environments/application-integrations/sql, gitops/scripts/m08_prerequisites.py and trusted secure profile transform.
- LAB30 — app/backend/app/integrations.py plus optional scoped versioned S3 and IAM Terraform.
- LAB31 — app/databricks/seed.sql and Databricks SQL adapter; approved OAuth service principal.
- LAB32 — separate AI service principal and chat-compatible endpoint; LLM_BASE_URL runtime reference.
- Read [runbook](OPERATOR-RUNBOOK.md), [cost and cleanup](COST-CLEANUP.md), [test cases](TEST-SCENARIOS.csv), [references](REFERENCES.md), [evidence](../../evidence/module08/VALIDATION.md).

## Local reproducibility
Run bash scripts/run_module08_tests.sh at root (Python 3.12/Linux amd64, Node 22, approved tools/dependency access, PostgreSQL server binaries installed for full CI gate). GitOps repo: bash security/check_module08_preview.sh. Tests execute SQLite migration and SDK HTTP fixtures locally; only the separate CI PostgreSQL cluster tests PostgreSQL DDL/locking. No cloud calls in unit tests.
