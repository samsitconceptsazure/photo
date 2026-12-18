# LAB 29 — Automated Aurora database migration
**Epic EP-08 / US-029 / TASK-029.** DBA + Platform + release manager; 3–4 hours after prerequisites.
## Scenario
Add a nullable delivery status to existing studio order schema without breaking previous readers. First revision builds isolated synthetic orders and second expands schema. No destructive contract change. An application rollback does not revert schema/data.

![Migration architecture](../diagrams/module08-migration.png)

## Procedures
1. Run pytest tests/test_module08.py -k alembic in backend with locked dependencies; also test blocked downgrade. Real SQLite migration, not Aurora. Run mandatory scripts/ci_postgres.sh on non-root approved PostgreSQL runner; missing binaries blocks CI.
2. DBA reviews [runbook](../module08/OPERATOR-RUNBOOK.md) sections 0–2 and SQL bootstrap. Confirm Aurora IAM auth/private SG, resource ID, encrypted backup and compatibility, exact approved sandbox.
3. Terraform plan separate migration role and association; review with security, saved apply only when authorized. Verify EKS console Access and IAM trust. Create approved platform SA, migration NetworkPolicy and CA ConfigMap before PreSync (runbook section 3).
4. Publish signed backend image through existing CI, enable reviewed profile in trusted CMP, Argo Sync. Verify migration job role, digest, release metadata, advisory lock, 2 revisions, successful transaction, and PostSync. Grant read only via DBA grant-read.sql; run sanitized aurora probe (runbook 4) and authenticated Next.js GET /api/aurora.
5. Negative: local downgrade blocked; separate PostgreSQL test lock contention and deliberate rollback; incorrect role/endpoint/CA should fail closed; no direct production changes. On failure stop promotion, assess schema/data compatibility; no automatic database rollback.
## Acceptance criteria
Forward-only additive migrations, separate workload role, fresh IAM token and TLS verification, scoped schema, advisory transaction lock, metadata match, complete revision history, non-destructive failure blocking sync, read-only old-reader compatibility.
## Definition of Done
Unit/SQLite/real PG CI, scan/sign evidence, approved external DBA backup + migration/role evidence, actual PreSync success/failure and compatibility verification. External criteria pending until tested.
