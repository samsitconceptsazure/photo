# Project 01 — Architecture and Foundation
**Labs 01–04 | Estimated 1–2 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
Synthetic UI/API; architecture/ownership inventory and access request. None; start from extracted original ZIP.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/aws.png)
![Proposed architecture](../../docs/diagrams/cicd.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 01 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 01
   ```
   Optional explicit capability (choose at first run; same flag on retry):
   ```bash
   ./run-module.sh 01 --install-deps
   ```
4. Review the current-state unknowns and target architecture, then install the pinned application dependencies once. Run the synthetic Next.js/FastAPI app build and health, outage and recovery tests. Record scope, role and dependency decisions in the original discovery/access templates.
5. Review private .guided-state/M01/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-01 — Current-State and Target-State Architecture](../../docs/labs/LAB-01.md) | Map existing vs proposed boundaries and private API | Review topology; verify public route reaches only UI | Signed topology and documented unknowns |
| [LAB-02 — End-to-End Enterprise CI/CD Architecture](../../docs/labs/LAB-02.md) | Explain commit-to-release and failure gates | Trace a fictional commit through same digests; confirm no CI-to-EKS prod path | Reviewed flow and trust boundary |
| [LAB-03 — Infrastructure Discovery and Gap Analysis](../../docs/labs/LAB-03.md) | Inventory sandbox and confirm ownership before changes | Run local preflight; optional read-only AWS discovery | Redacted inventory, gap register |
| [LAB-04 — Access Governance and Responsibility Matrix](../../docs/labs/LAB-04.md) | Propose identity roles and segregation | Approve access request; test unauthorized role denial later | Reviewed role matrix |

## AWS / service console procedure
AWS Console (approved read-only sandbox role): confirm account and us-east-1; VPC > subnets/route tables; EKS > clusters/networking; EC2 > load balancers/target groups; Route 53 > hosted zones; ACM > certificates; WAF > web ACLs; RDS > databases; ECR > repositories; S3, Secrets Manager, Parameter Store, Bedrock and CloudWatch. Record active, unknown and out-of-scope items separately. Review Databricks and Bitbucket access through their owners. Do not query secret values.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
bash samsitconcepts-studio-analytics/scripts/preflight.sh
# Read-only discovery only when the sandbox owner authorizes it:
export AWS_PROFILE="studio-lab-sso" EXPECTED_SANDBOX_ACCOUNT="<approved sandbox account>"
export AWS_REGION=us-east-1
aws sts get-caller-identity --profile "$AWS_PROFILE"
bash samsitconcepts-studio-analytics-infra/scripts/discover.sh --read-only
# Review docs/DISCOVERY.csv and docs/ACCESS-MATRIX.md; redact inventory.
```

## Positive and negative validation
- **Positive:** Both loopback services healthy; UI displays synthetic $773.00 and server-side dependency; three repo boundaries and approved sandbox scope identified.
- **Negative:** Stop only disposable backend; UI degrades and recovers. A mismatched AWS account must stop read-only discovery; no production access.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Architecture and dependency map, source/target distinction, bounded access matrix and local app health/outage proof. Actual sandbox inventory and owner review separately.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Local $0 incremental cloud cost. Read-only inventory does not create resources; planned foundation costs and exclusions in docs/COST-ESTIMATION.md. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Stop local app processes if started manually; retain shared dependencies and source. No AWS resource creation in this project. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-01: Architecture facts, approved sandbox boundary and topology sign-off.
- [ ] LAB-02: CI/CD trust boundary review (CI has no deploy permission).
- [ ] LAB-03: Redacted actual inventory and gap register.
- [ ] LAB-04: Role matrix approved by cloud/security owners.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
