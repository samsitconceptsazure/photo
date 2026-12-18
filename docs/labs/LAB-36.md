# LAB 36 — CI/CD rollback, recovery and business continuity
**EP-09 / US-036 / TASK-036** • SRE, DBA, Technical Lead, Release Manager • Suggested 3–5 hours with approved drill.

![Recovery](../diagrams/module09-recovery.png)

## Hands-on
1. Follow [recovery runbook](../module09/RECOVERY-RUNBOOK.md). Detect, classify, freeze further promotion, assess impact, open incident. Preserve actual redacted audit trail.
2. For app incident verify prior immutable pair from signed release and Git history, ECR retention and compatibility with current schema. Run recovery_plan.py; actual disposable Git history fixture verifies prior revision and wrong-compatibility rejection.
3. Create rollback lock PR using existing ancestor-only script. No git reset, no Argo direct/history rollback or kubectl undo. New R01–R07 recovery report and new approval, complete M09 full sync within window. Verify migration NOT run in strict rollback; restore prior app only.
4. For config: reviewed configuration revert and CMP rebuild; for DB: separate DBA assessment, PITR to new isolated cluster if approved; no automatic downgrade or restore. For external: dependency owner and approved degrade/restore, no automatic Bedrock/Databricks failover.
5. Observe app smoke, metrics and confirm restored release, stakeholder sign-off, timings and post-incident actions. Validate RTO/RPO only with actual approved drill; no invented numbers. Negative: retained digest missing, schema incompatible, wrong ancestor, prior evidence absent, expired approval, failed smoke.

## Acceptance criteria
Distinct four recovery pathways, exact historical pair, verified compatibility, evidence-bound approval, full GitOps sync, non-destructive validation, rollback excludes migration; data recovery independently approved and validated.
## Definition of Done
Actual sandbox recovery drill and measured timings, prior app restoration without data loss attributable to rollback, approved backup/restore evidence and RTO/RPO review, incident closure and follow-up. Local math/fixtures and Git checks only; live drill pending.
