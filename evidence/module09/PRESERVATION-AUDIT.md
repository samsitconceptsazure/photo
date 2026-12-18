# Cumulative project preservation audit

Baseline: verified Module 08 archive SHA-256 59adcd71527b9716c4109bc65b60e789368d7522846d70d6f2c037e04672a2a5.

Baseline files: 519. Current files: 568. Missing: 0. Added: 49. Modified: 17. Byte-identical baseline files: 502.

No repositories recreated, no prior file removed. Changes to pipeline/approval logic intentionally enforce new gates; default disabled profiles and historical local tests preserved.

## Modified baseline paths
- README.md
- REPOSITORY-TREE.txt
- docs/ACCESS-MATRIX.md
- docs/ARCHITECTURE.md
- docs/COST-ESTIMATION.md
- docs/COVERAGE-MATRIX.csv
- docs/LAB-ROADMAP.md
- docs/PROJECT-STATE.md
- docs/labs/README.md
- samsitconcepts-studio-analytics-gitops/README.md
- samsitconcepts-studio-analytics-gitops/bitbucket-pipelines.yml
- samsitconcepts-studio-analytics-gitops/scripts/argocd_generate.py
- samsitconcepts-studio-analytics-gitops/scripts/prepare_cmp_context.py
- samsitconcepts-studio-analytics-infra/README.md
- samsitconcepts-studio-analytics/README.md
- samsitconcepts-studio-analytics/bitbucket-pipelines.yml
- samsitconcepts-studio-analytics/scripts/ci_release.py

## Newly added paths
- docs/diagrams/module09-recovery.dot
- docs/diagrams/module09-recovery.png
- docs/diagrams/module09-recovery.svg
- docs/diagrams/module09-release.dot
- docs/diagrams/module09-release.png
- docs/diagrams/module09-release.svg
- docs/diagrams/module09-testing.dot
- docs/diagrams/module09-testing.png
- docs/diagrams/module09-testing.svg
- docs/labs/LAB-33.md
- docs/labs/LAB-34.md
- docs/labs/LAB-35.md
- docs/labs/LAB-36.md
- docs/module09/COST-CLEANUP.md
- docs/module09/OPERATOR-RUNBOOK.md
- docs/module09/README.md
- docs/module09/RECOVERY-CHECKS.csv
- docs/module09/RECOVERY-RUNBOOK.md
- docs/module09/REFERENCES.md
- docs/module09/TEST-SCENARIOS.csv
- evidence/module09/PRESERVATION-AUDIT.md
- evidence/module09/VALIDATION.md
- evidence/module09/backend.txt
- evidence/module09/ci-e2e-host.txt
- evidence/module09/cumulative-final.txt
- evidence/module09/frontend.txt
- evidence/module09/http.txt
- evidence/module09/postgres-gate.txt
- evidence/module09/schema-policy.txt
- evidence/module09/signed-cmp.txt
- samsitconcepts-studio-analytics-gitops/argocd/examples/policy.m09.json.example
- samsitconcepts-studio-analytics-gitops/release-assurance/README.md
- samsitconcepts-studio-analytics-gitops/release-assurance/authorization.json.example
- samsitconcepts-studio-analytics-gitops/release-assurance/edge-review.json.example
- samsitconcepts-studio-analytics-gitops/release-assurance/recovery-review.json.example
- samsitconcepts-studio-analytics-gitops/release-assurance/report.json.example
- samsitconcepts-studio-analytics-gitops/release-assurance/thresholds.json.example
- samsitconcepts-studio-analytics-gitops/scripts/deployment_verify.py
- samsitconcepts-studio-analytics-gitops/scripts/recovery_plan.py
- samsitconcepts-studio-analytics-gitops/scripts/release_assurance.py
- samsitconcepts-studio-analytics-gitops/scripts/release_decision.py
- samsitconcepts-studio-analytics-gitops/security/check_module09_preview.sh
- samsitconcepts-studio-analytics-gitops/tests/test_module09.py
- samsitconcepts-studio-analytics-infra/environments/application-integrations/sql/lab33-isolated-crud.sql
- samsitconcepts-studio-analytics/scripts/ci_e2e.sh
- samsitconcepts-studio-analytics/tests/test_module09_e2e.py
- scripts/demo_module09_http.py
- scripts/demo_module09_signed_cmp.py
- scripts/run_module09_tests.sh
