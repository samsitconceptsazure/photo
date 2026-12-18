# LAB 28 — End-to-End Application Security
**Epic EP-07 / US-028 / TASK-028.** Roles: Cloud architect, security, QA and release manager. Approx learner time: 3–4 hours.

## Scenario
Approved studio operator accesses synthetic dashboard only after Google OIDC SSO, then ALB signed assertion is checked in the private API. No public backend. Edge admin validates DNS, cert, WAF, security groups, private targets and ALB auth. New external configuration is proposed; no claims of actual production behavior.
![Security flow](../diagrams/module07-security.png)

## Procedure
1. Read [runbook](../module07/OPERATOR-RUNBOOK.md) section 4. Get approved test domain/client, exact ALB ARN and issuer, no plaintext client secret. Review listener rule authenticate-oidc before forward; verify Google callback and secure session policy. AWS Console Route 53, EC2 > Load Balancers > Listeners/Target groups/Security, ACM, WAF. Do not expose an insecure demo; signed session header traverses HTTP in private synthetic-only lab. Full internal TLS is a separate external design and mandatory before confidential/public use.
2. Secure profile activation: new signed digest pair through Bitbucket, separately protected runtime_security/dev.json PR, reviewed immutable CMP rebuild; exact trusted config fingerprint; no direct CI-to-EKS. Verify no secret/Ingress emitted, API ClusterIP port 8000, UI ClusterIP port 3000, default deny and allowlist. No QA/PROD configuration change.
3. Argo sync and private PostSync hook verify version, dependencies, restricted unauthenticated page and 401 /api/dashboard. Test signed login through approved sandbox edge, unlisted user denied, expired login and signature tampering rejected. Test HTTPS and WAF with non-destructive approved traffic, negative direct backend path; review private SG and NetworkPolicy actual CNI enforcement. No live tests have been run for this package.
4. Host tests: backend pytest -k 'real_ecdsa or bad_claims or secure_http'; frontend npm test; root cumulative tests. Review real EC signature tests with generated keys; test fake key URL header, token expiration/wrong issuer/signer/client and unsigned header rejection.
5. If failed, block promotion and edge access. Rollback to local-demo only with edge disabled; use M06 reviewed rollback process, verify data compatibility; no database recovery assumed.
## Acceptance criteria
Unsigned, expired, forged and unallowlisted claims denied; authenticated approved synthetic dashboard permitted; no client-side secret/token or public backend; secure configuration isolated; no broad egress; cloud edge/TLS/SG/CNI behavior independently validated. No guaranteed zero downtime.
## Definition of Done
Signed release and reviewed CMP, successful negative and positive external tests, release evidence, security and platform acceptance, remediation or documented blocking controls. Full TLS path required before confidential/public use. Mark live gates pending until passed.
