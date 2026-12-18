# LAB 27 — Aurora PostgreSQL IAM Database Authentication
**Epic EP-07 / US-027 / TASK-027.** Roles: DBA, platform and application engineer. Approximate learner time: 2–3 hours.

## Scenario
A dedicated application DB user gets temporary IAM signed tokens through Pod Identity, not the RDS master secret. Use verify-full TLS and approved AWS RDS CA. Pool opens at most three connections per replica; token freshness per physical connection, not per request. Existing established session continues past token TTL.

## Procedure
1. Use [runbook](../module07/OPERATOR-RUNBOOK.md) section 3. RDS console inspect private cluster, encryption, security group, IAM auth. Confirm resource ID, endpoint, and database user. DBA reviews bootstrap.sql; grant LOGIN, rds_iam, CONNECT only to dedicated role, review PUBLIC grants. No writes, migrations or schema ownership here; LAB29.
2. Review IAM rds-db:connect exact resource ID/user; ensure master secret cannot be read. Download official CA, record hash and create approved CA ConfigMap before deployment; verify network 5432 only to approved private ranges.
3. Backend pytest -k 'auth_token or role or secure_http' exercises fresh mocked RDS token generation per connection, hash mismatch and TLS options, readiness failure. These tests do not connect to PostgreSQL. Live run the sanitized readiness diagnostic from the approved API pod; verify SELECT 1/current_user and SSL sessions in DBA console.
4. Negative test: simulate unauthorized DB user/resource; test incompatible CA using local fixture; for live negative only dedicated denied test role with authorization. Test readiness 503 while isolated dependency unavailable and recovery; no production disruption. Liveness must not depend on DB.
## Acceptance criteria
Exact rds-db:connect IAM scope, no DB password stored, correct username and endpoint, certificate/hostname verification, fresh token per new connection, bounded pool and read-only verification; unauthorized access rejected.
## Definition of Done
Host tests plus verified Aurora SSL session and read-only probe, effective SQL privilege review, denied access and recovery evidence; DBA approval. Live tests pending if external resources unavailable.
