# LAB 34 — Production release approval and governance
**EP-09 / US-034 / TASK-034** • Product Owner, Technical Lead, QA, Security, DBA, SRE, Release Manager • Suggested 2–4 hours.

![Release architecture](../diagrams/module09-release.png)

## Hands-on
1. Read [operator runbook section 3](../module09/OPERATOR-RUNBOOK.md). Verify Bitbucket protected config/merge checks, release ticket and actual approvals, ECR digest, signed envelope and existing scan evidence.
2. Platform/security configure reviewed M09 policy and digest-pinned CMP; use separate trusted evidence mount. Verify role membership and approval identity outside Git.
3. Propose QA or PROD lock copying unchanged digest pair from upstream. Draft report and legacy approval; actual custodian fills only independently reviewed outcomes. Seven readiness artifacts; distinct seven roles; no author self-approval. Window approved UTC, max 24h; evidence ≤48h old at approval.
4. Review PR diff; after protected merge, verify exact lock/config and report, approved merged revision and current window. CLI M09 verify refuses incomplete evidence. Argo CMP independently verifies signed envelope.
5. Tests: reject missing approvals, wrong config/envelope/lock, wrong role, repeated reviewer, stale or failed evidence, wrong environment, closed window, missing artifact, changed SHA. Local signed fixture never publish.

## Acceptance criteria
Approved release ticket, QA/regression, security review, digest, protected PR, DB, rollback/monitoring readiness and distinct role approvals, independently trusted evidence hashes. Full sync only through release authority; no direct CI deploy. QA/PROD require M09 strict policy in CMP entrypoint. Hook starts within window; no forced interruption after start.
## Definition of Done
Hosted protection, custodian and role identity verified, secure QA/PROD external configuration complete, exact signed live evidence, actual blocked/unblocked cases and audit logs observed. Local policy tests done; live and external governance pending.
