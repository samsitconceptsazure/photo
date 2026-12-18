# LAB 40 — Infrastructure Automation and Operational Handover
**EP-10 / US-040 / TASK-040** • Cloud Architect, DevOps, Security, SRE, Product Owner • 4–6h plus approved sandbox.
![Parallel delivery](../diagrams/module10-delivery.png)
## Hands-on
1. Read [Infrastructure CI/CD](../module10/INFRASTRUCTURE-CICD.md) and [handover](../OPERATIONAL-HANDOVER.md). Review existing resource ownership and separate Terraform roots; no recreation of existing production foundation.
2. Run terraform fmt -check and init -backend=false/validate on independent observability root, then policy tests; no cloud credentials. Existing approved security scanner pipeline and custom no-state validation stage are separate from apply.
3. With explicit sandbox approval, use AWS S3 console state setup and KMS policies documented in runbook. Set private backend/variables, scoped plan role, clean reviewed commit. Generate saved plan; review redacted plan guard result. Test fixture create/update allowed; deletion, replacement, drift, unknown resources blocked. Never apply fixture plan.
4. Separate reviewer approves plan hash, scope, state path, commit, risk/cost/window. Authorized operator verifies independently recorded hash and current session then applies the exact saved plan. Validate outputs, existing infrastructure untouched, no diff, metrics and alarms. Review drift without auto-remediation.
5. Demonstrate operational handover using KT agenda and pending signoff matrix. Complete all external gates before asserting production readiness. Verify RTO/RPO with real separate approved drills. Record evidence, approvals, external blockers and costs.
6. Cleanup via separate reviewed destroy plan for dedicated monitoring resources only; preserve shared foundation and state; do not delete evidence or KMS key.

## Acceptance Criteria
Separate app and infra flows, locked encrypted remote state, exact-plan guard and authorization, ownership safeguards, actual approved infrastructure validation and documented stakeholder handover.
## Definition of Done
Local checks and approved provider schema/scan checks pass; live apply/drift/cleanup and monitoring evidence recorded; owners accept all handover deliverables and actual operational responsibilities. No automatic production apply or signoff.
