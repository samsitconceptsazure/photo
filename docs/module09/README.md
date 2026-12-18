# Module 09 — Testing, release management and production readiness

**SamsITConcepts Studio Analytics | Enterprise CI/CD capstone**  
LAB33–36 • EP-09 / US-033–036 • cumulative 36/40 labs of implementation material (90%, not cloud completion)

## Business outcome
Prove the exact version of a synthetic photography studio analytics application before promoting it, prevent incomplete/failed evidence from authorizing a release, observe a full Argo CD deployment, and select safe recovery rather than blindly rolling back data. The original employer architecture is a reference only. PROD here is a dedicated sandbox rehearsal; no production account or customer data. DEV and QA remain proposed.

| Lab | Outcome | Implementation |
|---|---|---|
| 33 | 25-scenario matrix, PR/unit and end-to-end checks, mandatory gates | app/scripts/ci_e2e.sh, app/scripts/ci_release.py, GitOps matrix and assurance verifier |
| 34 | Evidence and segregated approval for exact lock, config and signed envelope | GitOps/scripts/release_assurance.py, policy.m09.json.example, trusted CMP checks |
| 35 | Full sync window, rolling verification, safe HTTP checks, metrics decision | GitOps/scripts/deployment_verify.py, release_decision.py, PreSync -5 gate |
| 36 | Historical digest recovery plan, compatibility gate, independent DB/config/external recovery | GitOps/scripts/recovery_plan.py, existing rollback PR script, M09 recovery evidence, rollback migration suppression |

Read [operator runbook](OPERATOR-RUNBOOK.md), [25-case matrix](TEST-SCENARIOS.csv), [recovery runbook](RECOVERY-RUNBOOK.md), [cost and cleanup](COST-CLEANUP.md), [references](REFERENCES.md), [actual validation](../../evidence/module09/VALIDATION.md). Start with [LAB33](../labs/LAB-33.md).

## Key design decisions
- The release artifact is the same independently built frontend/backend SHA-256 pair. Host E2E rebuilds test-only output; it never becomes a promoted image.
- M09 has an additional post-build gate: QA requires twelve live DEV cases; PROD requires all 25 mandatory live QA cases; application rollback requires seven recovery cases. No simulation or local evidence passes the live gate. Evidence attachment SHA-256s and approvals are matched to the exact release/lock/config/envelope.
- The existing signed envelope remains verified by CMP. Records are independently curated by a custodian in a read-only volume; checksums do not authenticate the truth of a test, so organizational identity, signed change record, actual role membership, evidence collection and access control are necessary.
- M09 CMP entrypoint requires new assurance policy for QA/PROD and DEV rollback. Previous local-fixture API and Module 06 demonstrations remain available for learning. Existing installations must rebuild/pin the new CMP and forbid an old sidecar, legacy pathways and selective sync in the controlled release service.
- The window check is a PreSync Job at wave -5; normal preflight/migration wave -1 follows; backend wave 0, frontend wave 1, PostSync 10. Rollback replaces migration job with metadata-only preflight. Window checks start authorization at hook execution; they do not forcibly terminate an in-progress sync at end of window. This keeps post-window drift comparison possible.
- Manual/partial sync may skip hooks; a full sync is mandatory and external privilege design must prevent bypass. Kubernetes admin or a compromised evidence custodian remains a privileged trust boundary. No Bitbucket-to-EKS apply.
- M07/M08 real-style secure profile remains DEV only. Secure QA/PROD, actual SSO, internal TLS, ALB/WAF, database and external dependencies must be separately provisioned/reviewed and extended before actual gate completion. No downgraded standard or fictitious pass is provided. PROD local-demo cannot receive a secure release confirmation.
- All runtime profiles and release locks ship disabled/uninitialized. No live role IDs, hosts, URLs, tokens or infrastructure created. Example roles and thresholds are placeholders for organizational approval, not target SLOs.
