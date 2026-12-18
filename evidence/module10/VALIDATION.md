# Module 10 validation evidence — 2026-12-17
The exact cumulative Module 09 ZIP was extended; no real AWS, hosted Bitbucket, Jira, Google OIDC, Argo or Databricks activity was performed. All 40 labs now have manuals and mappings; not all live acceptance criteria have been fulfilled.

| Check | Result | Evidence |
|---|---|---|
| Root/app/GitOps/infrastructure unit tests | PASS: 12 + 79 + 167 + 28 = 286 | cumulative-tests.log |
| Backend | PASS: 51 tests, 3 subtests; Ruff passed; FastAPI/TestClient dependency deprecation warning | backend-tests.log |
| Frontend | PASS: 5 Node tests, lint, Next.js production build, TypeScript; Node proxy experimental warning | frontend-tests.log |
| Actual host HTTP | PASS: Next.js standalone and FastAPI on loopback; real host synthetic app requests, 12 EMF events and 3 matching trace IDs; wrong release and backend outage rejected | http-correlation.log |
| Kubernetes preview regression | PASS: 66 built-in resources schema-valid and 528 Conftest policy evaluations | schema-policy.log |
| Signed-CMP regression | PASS: actual offline Cosign and Kustomize verification using fictional release/evidence, dev/qa/prod preview and rejection checks; no real signing authority/registry | signed-cmp.log |
| Incident scenarios | PASS: 40 tabletop records with hold status; fixture-only, no actual injection | tabletop-drills.json and test_module10.py |
| Jira/KPI | PASS: 170 proposed issues, 150 import-review rows (no potential bugs), calculated plan counts, 25% simulated KPI formula then cleared, saved XLSX ZIP/XML integrity, formulas and blank inputs checked; three sheets rendered | workbook-validation.log; overview.png, backlog.png, kpis.png |
| Terraform | PASS formatting; cached init -backend=false completed; provider schema validation BLOCKED by process plugin handshake/socket restriction, no actual plan/apply. Cache init locally unauthenticated; delivery uses existing locked provider checksums from artifact root (verify platform and official source before live use). Scope guard tests pass using synthetic plan JSON | terraform-validation.log, cumulative-tests.log |
| Alert/telemetry backend | NOT RUN: real CloudWatch EMF ingestion, Container Insights, OTel/X-Ray spans, SNS subscription/receipt, Databricks and paid AWS integration probes | LAB37/38 external procedures |
| Hosted infrastructure delivery | NOT RUN: actual Bitbucket security scanning, hosted PRs, remote state lock, plan, apply, drift and cleanup, stake-holder signoff | LAB40 and OPERATIONAL-HANDOVER.md |
| Docker/PostgreSQL/Checkov | Docker/PostgreSQL unavailable in prior environment; not re-run. Checkov external dependency/approval blocked earlier and not bypassed. Real vulnerability and PostgreSQL gates remain required | evidence/module08 and module09 |
| Jira actual data | NOT RUN: tenant import, issue links, actual status and engineering measurements | LAB39 |
| Secure QA/PROD | NOT IMPLEMENTED as a real secure environment; proposed overlays, separate security configuration and approval design required. Never use sandbox preview as prod. | M07–09 |

Tests ran against extracted source using cached verified dependency environments. Frontend package-lock matched the previously installed dependencies, then actual build was executed. No package reinstall claimed. Loopback uses fictional release metadata; no ECR image digest claim. No actual OTel collector or metrics delivery; user must follow independently approved configuration. CloudWatch metric thresholds are illustrative. Current release paths are planned examples, no organization identifiers or actual credentials.
