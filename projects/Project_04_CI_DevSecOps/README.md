# Project 04 — Continuous Integration and DevSecOps
**Labs 12–15 | Estimated 3–4 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
CI/OIDC, source and supply-chain gates; no Kubernetes credentials. Complete Project 03 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/module04-ci.png)
![Proposed architecture](../../docs/diagrams/module04-identity.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 04 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 04
   ```
4. Keep existing ECR artifacts and dependency locks. Review Bitbucket PR/main pipeline YAML and run source/governance, security-envelope and application validation tests. Exercise signed evidence/tamper rejection fixtures before hosted runner setup.
5. Review private .guided-state/M04/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-12 — Secure Container Software Supply Chain](../../docs/labs/LAB-12.md) | Trusted pinned base and no unapproved critical vulnerabilities | Actual local Gitleaks and Cosign blob sign/tamper; Syft source SBOM; report fixture gates; real image scan/signature pending | SBOM, scan, verification output |
| [LAB-13 — Passwordless Bitbucket AWS OIDC Authentication](../../docs/labs/LAB-13.md) | Short-lived CI identity and repo/env restriction | OIDC claim fixtures and environment sanitization; Terraform fmt/init; STS trust requires hosted sandbox | Trust policy and sanitized role result |
| [LAB-14 — Automated Bitbucket CI Pipeline](../../docs/labs/LAB-14.md) | Parallel PR checks; protected main publication | Actual host frontend/backend checks; local GitOps proposal; YAML parse; hosted runner/pipeline external | Pipeline logs and release metadata |
| [LAB-15 — Shift-Left DevSecOps Controls](../../docs/labs/LAB-15.md) | Block unapproved risk; exception with expiry | Actual Gitleaks, Semgrep, Checkov, Kubeconform and Conftest fixtures; Trivy unavailable; two distinct ECR KMS policy findings remain open | Policy reports and remediation |

## AWS / service console procedure
Bitbucket > Pipelines > Settings enable only approved runner and protected deployment environment; Repository settings > OpenID Connect record issuer/audience/UUIDs. AWS IAM > Identity providers and Roles review exact trust conditions; KMS > signing key verify owner; ECR > approved two repos review scoped actions. In Pipelines > run inspect required gates and artifact evidence; no kubeconfig.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
# Read-only review:
aws sts get-caller-identity --profile "$AWS_PROFILE"
aws iam list-open-id-connect-providers --profile "$AWS_PROFILE"
# In infra/environments/ci-identity, use LAB13 reviewed variables and saved plan.
# Bitbucket owner runs approved PR/main and guarded release-sandbox steps in UI.
# Do not paste OIDC JWT or run release code using static credentials.
bash scripts/run_module04_tests.sh
```

## Positive and negative validation
- **Positive:** Source policy, security envelope and required automated checks pass; actual approved CI obtains temporary STS role and verified image pair.
- **Negative:** Reject tampered signature, missing scan evidence, wrong repo/environment subject or forbidden deployment action. Actual scan findings fail policy unless reviewed exception.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Actual hosted parallel frontend/backend checks, approved scanner reports, SBOM/signatures, scoped OIDC and immutable ECR artifact; local mocks never count as security scan or hosted CI.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Local $0; CI minutes, scanner licences/registries, KMS signing requests and registry usage. Existing ECR reused. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Keep release evidence and immutable digests, rotate or revoke temporary authorized access only via owner. No IAM deletes in runner. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-12: Actual scanner/SBOM/signature evidence.
- [ ] LAB-13: OIDC scope and actual STS positive/denial proof.
- [ ] LAB-14: Hosted PR/main/release pipeline success and controlled failure.
- [ ] LAB-15: Security gate/exception/rejection review.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
