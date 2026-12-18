# Module 07 → Module 08 preservation audit

Baseline SHA-256: 06f3c1dbb9c7df1adbeb217c1a07f8baf9b0d1487262d5758eecffd2cc518863

Baseline files: 463

Removed: 0

Changed baseline files (17):
- SamsITConcepts_Studio_Analytics/README.md
- SamsITConcepts_Studio_Analytics/docs/ACCESS-MATRIX.md
- SamsITConcepts_Studio_Analytics/docs/ARCHITECTURE.md
- SamsITConcepts_Studio_Analytics/docs/COST-ESTIMATION.md
- SamsITConcepts_Studio_Analytics/docs/COVERAGE-MATRIX.csv
- SamsITConcepts_Studio_Analytics/docs/PROJECT-STATE.md
- SamsITConcepts_Studio_Analytics/docs/labs/README.md
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-gitops/bitbucket-pipelines.yml
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-gitops/scripts/prepare_cmp_context.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-gitops/scripts/security_profile.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/main.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/requirements-dev.lock
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/requirements-dev.txt
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/requirements.lock
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/requirements.txt
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/frontend/lib/runtime.mjs
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/scripts/ci_backend.sh

Added before this audit (55):
- SamsITConcepts_Studio_Analytics/docs/diagrams/module08-integrations.dot
- SamsITConcepts_Studio_Analytics/docs/diagrams/module08-integrations.png
- SamsITConcepts_Studio_Analytics/docs/diagrams/module08-integrations.svg
- SamsITConcepts_Studio_Analytics/docs/diagrams/module08-migration.dot
- SamsITConcepts_Studio_Analytics/docs/diagrams/module08-migration.png
- SamsITConcepts_Studio_Analytics/docs/diagrams/module08-migration.svg
- SamsITConcepts_Studio_Analytics/docs/labs/LAB-29.md
- SamsITConcepts_Studio_Analytics/docs/labs/LAB-30.md
- SamsITConcepts_Studio_Analytics/docs/labs/LAB-31.md
- SamsITConcepts_Studio_Analytics/docs/labs/LAB-32.md
- SamsITConcepts_Studio_Analytics/docs/module08/COST-CLEANUP.md
- SamsITConcepts_Studio_Analytics/docs/module08/OPERATOR-RUNBOOK.md
- SamsITConcepts_Studio_Analytics/docs/module08/README.md
- SamsITConcepts_Studio_Analytics/docs/module08/REFERENCES.md
- SamsITConcepts_Studio_Analytics/docs/module08/TEST-SCENARIOS.csv
- SamsITConcepts_Studio_Analytics/evidence/module08/VALIDATION.md
- SamsITConcepts_Studio_Analytics/evidence/module08/backend.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/checkov-status.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/cumulative.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/dependency-install.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/frontend.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/local-smoke.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/postgres-runner.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/schema-policy.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/signed-cmp.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/terraform-fmt.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/terraform-static.txt
- SamsITConcepts_Studio_Analytics/evidence/module08/terraform-validate.txt
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-gitops/runtime_security/dev.m08.json.example
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-gitops/scripts/integration_contract.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-gitops/scripts/m08_prerequisites.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-gitops/security/check_module08_preview.sh
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-gitops/tests/test_module08.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-infra/environments/application-integrations/.terraform.lock.hcl
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-infra/environments/application-integrations/main.tf
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-infra/environments/application-integrations/sql/bootstrap.sql
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-infra/environments/application-integrations/sql/grant-read.sql
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-infra/environments/application-integrations/terraform.tfvars.example
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-infra/environments/application-integrations/tests/sandbox.tftest.hcl
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics-infra/environments/application-integrations/variables.tf
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/integration_contract.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/integration_probe.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/integrations.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/migrate.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/migrations/__init__.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/migrations/env.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/migrations/versions/__init__.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/migrations/versions/r01_orders.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/app/migrations/versions/r02_delivery.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/backend/tests/test_module08.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/databricks/seed.sql
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/frontend/app/api/aurora/route.ts
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/scripts/ci_postgres.py
- SamsITConcepts_Studio_Analytics/samsitconcepts-studio-analytics/scripts/ci_postgres.sh
- SamsITConcepts_Studio_Analytics/scripts/run_module08_tests.sh
