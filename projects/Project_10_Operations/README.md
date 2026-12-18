# Project 10 — Observability, Incident Management, Agile Delivery and Operational Handover
**Labs 37–40 | Estimated 3–4 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
Telemetry, 40 incident drills, Jira/KPI mapping, protected Terraform and handover. Complete Project 09 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/module10-observability.png)
![Proposed architecture](../../docs/diagrams/module10-delivery.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 10 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 10
   ```
4. Build frontend and run cumulative suite/real loopback telemetry; execute 40 tabletop scenarios and 170-row backlog generation without touching actual Jira, calculate KPI on empty input as unknown, validate protected infrastructure workflow. Review all prior external gaps and draft handover.
5. Review private .guided-state/M10/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-37 — End-to-End CI/CD and Application Observability](../../docs/labs/LAB-37.md) | Release correlation across services | LAB37 enabled/disabled, redaction, wrong source SHA, host correlation; approved sandbox collector and CloudWatch | Dashboard screenshots and trace IDs |
| [LAB-38 — CI/CD Alerting and Incident Troubleshooting](../../docs/labs/LAB-38.md) | 40 isolated fault scenarios with diagnosis | LAB38 tabletop all 40 potential faults, hold on unvalidated and incompatible rollback | Incident timelines; prevention notes |
| [LAB-39 — Jira Agile Delivery and Engineering KPIs](../../docs/labs/LAB-39.md) | Build issue map and real metrics formulas | LAB39 verify issue counts/hierarchy, KPI fixture and empty inputs | Issue export and KPI definitions |
| [LAB-40 — Infrastructure Automation and Operational Handover](../../docs/labs/LAB-40.md) | Protected infrastructure changes and final handover | LAB40 fixture plan scope checks; fmt; external state, plan, apply, drift, handover | Plan/apply logs, sign-off and cost review |

## AWS / service console procedure
CloudWatch > log groups, dashboards, alarms; SNS > encrypted topic and confirmed subscription; EKS Container Insights only when owner approves; ECR/Argo/ALB/Aurora/NAT/S3/Bedrock and Databricks native evidence review. Jira > sandbox project import after review (real defects only); review board/sprints/kpis. Terraform state bucket/key, lock and ownership in S3/IAM (approved account).

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
aws sts get-caller-identity --profile "$AWS_PROFILE"
aws cloudwatch describe-alarms --profile "$AWS_PROFILE" --region us-east-1
# Existing dedicated observability root; fmt only before authorized init/plan:
(cd samsitconcepts-studio-analytics-infra/environments/observability && terraform fmt -check)
python3 scripts/incident_drill.py F40
# Follow module10/INFRASTRUCTURE-CICD.md for protected reviewed plan and apply.
# Never apply using an unrelated state root; do not recreate shared infrastructure.
```

## Positive and negative validation
- **Positive:** Actual loopback matching correlation IDs, telemetry sanitization, policy and plan fixture accepted; 40 potential incidents and backlog/KPI formulas reproducible.
- **Negative:** Wrong digest, deleted/replaced/unapproved Terraform resource, missing metrics, unvalidated recovery or duplicate KPI event must block or remain unknown.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Real collector/alert receipt, approved state+plan/apply/cleanup and all owner signoff; actual Jira/delivery metrics only after measurement. Local tabletop not incident closure.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Custom EMF metrics, logs ingestion/query/storage, dashboards, alarms, SNS, KMS, state and OTel/Container Insights separately; see existing illustrative estimate, recheck pricing. Local $0 AWS. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

After sign-off, follow per-module reverse dependency cleanup. Verify actual billing/retention and owner approval. Never automatically destroy cloud resources or delete state, ECR digests or backups. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-37: Actual sandbox monitoring, log/digest correlation and alert notification; optional trace validation.
- [ ] LAB-38: Approved incident drill and measured recovery.
- [ ] LAB-39: Reviewed Jira board and actual KPI data, not invented progress.
- [ ] LAB-40: Actual state/plan/apply protection, cleanup and stakeholder sign-off.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
