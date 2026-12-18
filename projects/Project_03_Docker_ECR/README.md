# Project 03 — Containerization and Amazon ECR
**Labs 09–11 | Estimated 2–3 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
Independent UI/API builds and immutable ECR candidate policy. Complete Project 02 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/m03-containers.png)
![Proposed architecture](../../docs/diagrams/m03-ecr.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 03 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 03
   ```
   Optional explicit capability (choose at first run; same flag on retry):
   ```bash
   ./run-module.sh 03 --docker
   ```
4. Reuse locked dependencies. Build/test frontend and backend host artifacts independently. Optional --docker builds unique local-only image tags and performs isolated Compose smoke; default host mode intentionally does not claim container proof. ECR provisioning/publishing follows the approved sandbox workflow.
5. Review private .guided-state/M03/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-09 — Next.js Production Container Lifecycle](../../docs/labs/LAB-09.md) | Standalone multi-stage non-root UI image | Node22 npm ci/lint/test/build/tsc and host standalone HTTP; Docker UID/port/health pending | Build logs, lock, scan and smoke |
| [LAB-10 — FastAPI Production Container Lifecycle](../../docs/labs/LAB-10.md) | Non-root private API with health/version | Hash-locked install, Pytest, invalid hash and profile, host probe; Docker UID/health pending | Test report, digest, scan |
| [LAB-11 — Secure Amazon ECR Artifact Management](../../docs/labs/LAB-11.md) | Separate UI/API repos and retained approved digests | Terraform init/fmt, mocked contract inputs, Git tag dry run, GitOps fixture; real plan/apply, image push, scan, pulls pending | ECR lifecycle/policy evidence |

## AWS / service console procedure
AWS Console > ECR > Private registry > repositories: inventory existing prefix and ownership. Inspect encryption, immutable tags, image scanning, lifecycle and tag/digest details. IAM > policies inspect scoped publisher/puller; separate image pull from runtime identity. Approve Terraform changes before apply. No existing repo recreation.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
# Optional local container exercise using the runner:
./run-module.sh 03 --docker
# ECR operator: use the exact approved sandbox profile and values from LAB11/ECR-RUNBOOK.
aws sts get-caller-identity --profile "$AWS_PROFILE"
aws ecr describe-repositories --profile "$AWS_PROFILE" --region us-east-1
# Only after ownership review: cd to infra/environments/artifacts and follow reviewed plan.
# Use ECR-RUNBOOK.md for actual scoped plan, publication and digest retrieval.
```

## Positive and negative validation
- **Positive:** Host build, tests and loopback health succeed. Optional Docker UI is loopback-only/non-root and API has no host port. Approved ECR signed/immutable digest recorded.
- **Negative:** Reject wrong repository/account, invalid metadata and tag replacement. No broad IAM, no public API, no credential embedded in images.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Independent Docker images built and inspected in real optional execution; ECR plan/actual immutable push and digest evidence from authorized owner. Host-only checkpoint does not satisfy live criteria.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Local $0 AWS; storage GB-month + scan/registry transfer and CI minutes; reuse owned ECR repositories. Use docs/module03/COST-AND-CLEANUP.md. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Retain approved images/digests needed for later modules. Optional runner tags are unique; inspect exact image IDs before manually removing only owned tags. Never prune shared Docker/ECR. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-09: Actual frontend Docker build/security/health evidence.
- [ ] LAB-10: Actual backend Docker build/private networking/health evidence.
- [ ] LAB-11: Approved ECR ownership, plan/apply, scan and immutable digest publication.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
