# Project 06 — Argo CD and GitOps Continuous Deployment
**Labs 21–24 | Estimated 2–3 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
Trusted CMP and Argo reconciliation/promotion; staged deployment. Complete Project 05 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/m06-argocd.png)
![Proposed architecture](../../docs/diagrams/m06-waves.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 06 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 06
   ```
4. Create disposable local signed CMP fixture; include verified release and operator policy, observe desired/live drift fixture, hook sequence and promotion decision. Do not apply generated manifests. Continue on same EKS sandbox after approved prerequisites.
5. Review private .guided-state/M06/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-21 — Argo CD Continuous Deployment Architecture](../../docs/labs/LAB-21.md) | Restricted destination and read-only Git credentials | LAB-21.md and operator runbook; sandbox-only installation; source, destination, role and read-only repository validation | App health, tree, repo policy |
| [LAB-22 — GitOps Reconciliation and Drift Detection](../../docs/labs/LAB-22.md) | Authorized demonstration of manual config drift | LAB-22.md; selected drift comparison; approved DEV annotation drill | Before/after state and events |
| [LAB-23 — Controlled Multi-Environment Promotion](../../docs/labs/LAB-23.md) | DEV auto, controlled QA and PROD approval | LAB-23.md; exact digest, signed evidence, external approval and DEV auto / QA PROD manual sync | PR history, digest equality |
| [LAB-24 — Argo CD Sync Waves and Deployment Sequencing](../../docs/labs/LAB-24.md) | Separate prerequisites; migration fail stops rollout | LAB-24.md; separate prereqs; PreSync metadata and PostSync smoke Jobs; real migration LAB29 | Job logs, Argo event sequence |

## AWS / service console procedure
EKS > cluster > workloads verify dedicated Argo installation and controller role; review repo-server sidecar, evidence volume and scopes. Argo UI > Settings > Repositories (read-only GitOps), Projects (exact source/destinations), Applications > Details, resource tree, sync/health/history. No CI Kubernetes access; secure login and TLS.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
# Explicit read-only scope before operator work:
python3 samsitconcepts-studio-analytics-infra/scripts/verify_argocd_scope.py --profile "$AWS_PROFILE" --account "$SANDBOX_ACCOUNT" --cluster "$SANDBOX_CLUSTER" --context "$CTX" --environments dev
kubectl --context "$CTX" -n argocd get pods,svc
argocd app get studio-analytics-dev --hard-refresh
argocd app diff studio-analytics-dev
argocd app history studio-analytics-dev
# Follow reviewed module06/OPERATOR-RUNBOOK.md to build trusted CMP, store evidence and approve sync.
```

## Positive and negative validation
- **Positive:** Signed digest evidence rendered by trusted CMP; source/destination allowlist; drift comparison and ordered hooks validated.
- **Negative:** Null lock, wrong account/app/config, tampering, unapproved QA/PROD and revision override denied; wrong hook fails.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Actual approved Argo config and observed health/sync/history/rollback evidence after protected GitOps PR; only local fixture completed automatically.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Argo controller/repo-server/node capacity, CMP registry/storage, evidence PVC; existing EKS/ECR reused; see module06 cost guide. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Retain Argo and evidence; cleanup only approved dedicated instance after final project. Do not delete unrelated Applications/AppProjects or shared PVC. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-21: Actual Argo components/RBAC/CMP/repo connection.
- [ ] LAB-22: Observed reconciliation/drift and safeguards.
- [ ] LAB-23: Real promotion evidence and independent approval as applicable.
- [ ] LAB-24: Sync waves and migration hook failure/health assessment.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
