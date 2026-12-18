# Project 09 — Testing, Release Management and Production Readiness
**Labs 33–36 | Estimated 2–3 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
25 validation cases, release approval, deployment and recovery governance. Complete Project 08 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/module09-testing.png)
![Proposed architecture](../../docs/diagrams/module09-recovery.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 09 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 09
   ```
4. Reuse locked artifact, run backend/frontend/loopback and signed assurance fixtures, validate 25-case test matrix and rollback policy. Prepare but do not invent production approval. Isolated secure DEV and QA/PROD design must be authorized before actual promotion.
5. Review private .guided-state/M09/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-33 — Complete Automated CI/CD Testing Strategy](../../docs/labs/LAB-33.md) | All 25 scenarios mandatory for applicable profile | LAB33; 25-case matrix, CI host E2E, mandatory PostgreSQL and security gates | Test report per ID and revision |
| [LAB-34 — Production Release Approval and Governance](../../docs/labs/LAB-34.md) | Separate technical/business approval and release window | LAB34; evidence hashes, 7 role approvals, exact release/lock/config/envelope, UTC window | Approvals and linked release record |
| [LAB-35 — Production Deployment and Smoke Testing](../../docs/labs/LAB-35.md) | Measure old/new capacity and critical integrations | LAB35; exact Git revision and imageID; full sync health; ALB/CloudWatch threshold review | Deployment history and timings |
| [LAB-36 — CI/CD Rollback and Recovery](../../docs/labs/LAB-36.md) | Separate app/config/data/external recovery | LAB36; prior ancestor/digest recovery, schema compatibility, separate recovery routes | Recovery timings and smoke verification |

## AWS / service console procedure
Bitbucket > PR/release run review exact commit/digests and tests. ECR > image digest/scan/sign evidence. Argo UI > Application > revision/health/sync/history; EKS > deployment rollout/readiness; ALB > targets; CloudWatch > scoped metrics/latency/errors. RDS > backups/PITR review with DBA. Review production-simulation change window and separate approvers.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
argocd app get studio-analytics-dev --hard-refresh
kubectl --context "$CTX" -n ui-dev rollout status deployment/studio-analytics-ui --timeout=120s
kubectl --context "$CTX" -n api-dev get deploy,pods
# Use actual deployment names from manifests, not an assumed production name.
# Maintain exact revision/evidence; module09/OPERATOR-RUNBOOK.md and RECOVERY-RUNBOOK.md
# define protected full-sync and approved Git revert. Never directly roll back a DB.
```

## Positive and negative validation
- **Positive:** Correct image pair/revision, independent signed assurance and approved window; local host outage/recovery and evidence validation; complete 25 case matrix reviewed.
- **Negative:** Wrong release hash, old evidence, unapproved window, migration incompatibility or failed smoke blocks promotion; existing data not restored by Git revert.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Real authorized QA/production-simulation evidence (all relevant gates), approval roles, controlled deployment and compatible recovery proof. No simulated score presented as production status.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Retain prior signed images and evidence; CI minutes, target capacity during rolling surge, metrics, controlled backup/restore cost; see module09 cost guide. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Retain rollback candidates and approved recovery records. No direct kubectl rollback, unsafe DB downgrade, or artifact deletion before retention review. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-33: All applicable actual 25-case validation evidence.
- [ ] LAB-34: Distinct approval/signature/release window and reviewed protected PR.
- [ ] LAB-35: Actual controlled sync/rollout/smoke and health evidence.
- [ ] LAB-36: Actual approved rollback or recovery exercise and compatibility review.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
