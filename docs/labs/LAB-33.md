# LAB 33 — Complete automated CI/CD testing strategy
**EP-09 / US-033 / TASK-033** • QA Engineer, Developer, SRE • Suggested 3–5 hours plus live environment setup.

![Quality gates](../diagrams/module09-testing.png)

## Objective
Unit, integration, contract, E2E, security, smoke, regression and controlled reliability tests for 25 exact scenarios across application, authentication, database, AWS integrations, Databricks, security and reliability. Positive tests must pass; negative tests must cause expected denial or degradation. Fail/unknown/missing evidence blocks required promotion.

## Hands-on
1. Review [25-case matrix](../module09/TEST-SCENARIOS.csv). Record local vs actual live scope.
2. Run backend lock installation, Ruff/Pytest & actual PostgreSQL migration runner; run frontend npm ci/lint/test/build/typecheck. Run host E2E via ci_e2e.sh or built-host smoke; see [runbook sections 1–2](../module09/OPERATOR-RUNBOOK.md). Host test proves dependency outage and recovery, not EKS or actual IAM.
3. In Bitbucket sandbox PR inspect parallel checks and E2E artifact. Introduce safe failing local test on feature branch. Verify pipeline stops, fix, new check passes. No changes to main directly.
4. Execute controlled DEV subset and QA full matrix with separate authorized data, identity and infrastructure. For isolated CRUD use DBA script; app remains read-only. Record sanitized output and exact digest/revision for each ID, negative result and timestamps.
5. Custodian rejects simulated/NOT_RUN/failed rows, stale data and artifact mismatch. Run targeted governance tests and review actual evidence.

## Acceptance criteria
- All 25 cases individually enumerated with test type, positive/negative procedure, expected outcome and evidence.
- PR/main/release include host E2E after parallel checks; artifact tied to current build/commit/hash; mismatched/silent fail stops release before AWS.
- No bypass on missing PostgreSQL/scan/host test or required live evidence. No paid service calls in unattended smoke.
- Legacy functions continue; DB writes confined to authorized disposable test DB.

## Definition of Done
All local tests and hosted checks evidenced; live test cases independently signed off and mapped to exact image pair; no required case failed/skipped; QA and Security approval retained. Local part delivered; cloud cases remain NOT_RUN until completed.
