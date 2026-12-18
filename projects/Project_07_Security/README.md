# Project 07 — Workload Identity, Secrets and Application Security
**Labs 25–28 | Estimated 3–4 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
Scoped workload identity, secrets, Aurora IAM and secure DEV. Complete Project 06 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/module07-identity.png)
![Proposed architecture](../../docs/diagrams/module07-security.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 07 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 07
   ```
4. Review workload identity and exact role/service account, runtime configuration, token callback and network security. Test mocked identity, secrets access, DB IAM token and signed OIDC assertion handling; validate secure DEV fictional manifest. Secure profile remains disabled until real approval.
5. Review private .guided-state/M07/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-25 — EKS Pod Identity and Workload Authentication](../../docs/labs/LAB-25.md) | Scoped app/migration roles separate from CI and image pulls | LAB-25.md; role and association; exact identity checks | Redacted association and caller identity; denied tests |
| [LAB-26 — Secrets and Runtime Configuration Management](../../docs/labs/LAB-26.md) | Read references at runtime; no plaintext secret | LAB-26.md; secret/parameter retrieval, caching, rotation and deny | Redacted retrieval and rotation evidence |
| [LAB-27 — Aurora PostgreSQL IAM Authentication](../../docs/labs/LAB-27.md) | Fresh IAM tokens for connections; no master secret | LAB-27.md; fresh IAM token per new connection, TLS and read-only readiness | TLS verified live SQL evidence, denied user |
| [LAB-28 — End-to-End Application Security Architecture](../../docs/labs/LAB-28.md) | Authenticate and authorize sessions; layered isolation | LAB-28.md; ALB signed claim verification; secure profile, egress and private backend | Approved edge login and denial; private connectivity and TLS evidence |

## AWS / service console procedure
EKS > Add-ons verify Pod Identity agent; Access > associations scope backend only. IAM > role trust/policy. Secrets Manager > metadata/version/rotation, SSM > approved path only, never reveal values. RDS > Aurora IAM and TLS; EC2 > security groups/private routing; ALB HTTPS listener, ACM, WAF and Google OAuth app exact callback; verify auth and denial.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
aws sts get-caller-identity --profile "$AWS_PROFILE"
aws eks list-pod-identity-associations --cluster-name "$SANDBOX_CLUSTER" --region us-east-1 --profile "$AWS_PROFILE"
kubectl --context "$CTX" -n api-dev get sa,deploy,networkpolicy
# Run module07/OPERATOR-RUNBOOK.md for reviewed Terraform, scoped config, verified CMP and real secure DEV tests.
# Do not print token, secret, environment dump, database password or ID token.
```

## Positive and negative validation
- **Positive:** No static credentials, scoped role/provider, fresh DB token/TLS checks, accepted valid auth claims and reviewed private network.
- **Negative:** Wrong account/role/URI, unauthorized resource, invalid signature/audience, expired token, missing config and public backend rejected.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Real DEV workload identity, secrets/config, IAM DB access and secure Google/ALB/WAF auth validated; QA/PROD security still separately designed and approved.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
IAM associations generally not direct resource charge; Secrets Manager, KMS, SSM advanced parameters, Aurora/ALB/WAF and network usage incur costs; module07 cost guide. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Retain approved DEV identity/config for Project 08. Rotate/revoke only owned secrets or role after dependent workloads stop; never delete shared keys/roles. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-25: Actual scoped Pod Identity and forbidden access check.
- [ ] LAB-26: Authorized secrets/config retrieval and denied unrelated access.
- [ ] LAB-27: Actual Aurora TLS/IAM DB login and denial.
- [ ] LAB-28: Secure SSO/session, TLS/WAF/private backend proof.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
