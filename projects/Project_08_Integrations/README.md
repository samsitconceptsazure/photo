# Project 08 — Database Migrations and Application Integrations
**Labs 29–32 | Estimated 3–4 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
Forward-only migration and bounded AWS/Databricks synthetic integrations. Complete Project 07 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/module08-migration.png)
![Proposed architecture](../../docs/diagrams/module08-integrations.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 08 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 08
   ```
   Optional explicit capability (choose at first run; same flag on retry):
   ```bash
   ./run-module.sh 08 --postgres
   ```
4. Run forward-only migration and integration tests, including local SQLite and mocked SDK/HTTP. Optional --postgres uses approved non-root PostgreSQL binaries for actual isolated DB tests. Validate fictional migration profile. Prepare externally approved synthetic data and bounded operator-only paid probes.
5. Review private .guided-state/M08/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-29 — Automated Aurora Database Migration Pipeline](../../docs/labs/LAB-29.md) | Backwards-compatible schema changes and recovery assessment | LAB-29; SQLite migration and guarded mandatory PG runner; PreSync identity and lock | Revision and lock evidence; backup readiness |
| [LAB-30 — Amazon S3 and Bedrock Integration Validation](../../docs/labs/LAB-30.md) | Upload/download, independently call approved model | LAB-30; versioned encrypted S3 synthetic round trip and bounded Converse | Versioned object verification and sanitized inference status |
| [LAB-31 — Databricks SQL Warehouse Integration](../../docs/labs/LAB-31.md) | Create synthetic data and read-only app reporting | LAB-31; scoped M2M OAuth + fixed synthetic Silver/Gold SQL | Warehouse counts, grants, query history |
| [LAB-32 — Databricks AI Gateway Integration](../../docs/labs/LAB-32.md) | Independent LLM integration; validate responses | LAB-32; independent AI OAuth and fixed chat request; approved operator probe | Usage and response validation evidence |

## AWS / service console procedure
RDS > database config/IAM/backups/PITR; verify migration role and job. S3 > bucket versioning/encryption/prefix restrictions. Bedrock > approved model/quota. Databricks > SQL warehouse, Unity Catalog Gold/Silver training schema grants, AI Gateway/serving and separate OAuth principals. Verify synthetic outputs; no customer data.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
# Optional actual isolated PostgreSQL gate:
./run-module.sh 08 --postgres
# Approved read-only AWS scope and migration/integration inspection:
aws rds describe-db-clusters --region us-east-1 --profile "$AWS_PROFILE"
kubectl --context "$CTX" -n api-dev get jobs,pods
# Use module08/OPERATOR-RUNBOOK.md for signed release, DBA-reviewed PreSync,
# bounded S3/Bedrock and Databricks SQL/AI probes. No unattended paid calls.
```

## Positive and negative validation
- **Positive:** Additive migrations succeed, incompatible downgrade denied; scoped data access and synthetic service response contracts pass.
- **Negative:** Migration lock/failed revision, wrong role/CA, blocked S3 prefix/model, throttling and invalid Databricks auth/query/inference fail safely; no automatic provider failover.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Actual PG CI, DBA approved backup/migration and compatible reader, real AWS and Databricks integration tests/denials; simulation not production proof.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Aurora capacity/storage/I/O, S3 requests/GB, Bedrock token use, Databricks DBU/serverless usage and separate grants; quotas cap paid probes; see module08 cost guide. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Retain schema/app release for Project 09. Do not drop DB or auto-downgrade. DBA approves synthetic-data and test resource cleanup; no shared warehouse termination. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-29: Actual isolated PostgreSQL CI and approved Aurora PreSync evidence.
- [ ] LAB-30: Actual bounded S3/Bedrock positive/negative probes.
- [ ] LAB-31: Approved synthetic Databricks SQL/Gold/Silver queries and grants.
- [ ] LAB-32: Actual AI Gateway auth/inference/negative and usage evidence.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
