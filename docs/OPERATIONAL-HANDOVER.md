# Operational handover and stakeholder acceptance (LAB40)
**Final curriculum package, not production authorization.** Every one of forty labs has a manual, reference path and evidence expectations. Local checks and simulation artifacts do not establish operational readiness. Previous modules ship disabled live profiles. No real environment provisioning, access, production changes, migration, restore, notification or Jira import is asserted.

| Deliverable | Project evidence / location | Owner / live exit check |
|---|---|---|
| Architecture and boundaries | ARCHITECTURE.md, diagrams/, COVERAGE-MATRIX.csv | Cloud Architect confirms sandbox/production ownership |
| Repository ownership and branch governance | REPOSITORY-DESIGN.md, module02/, each README | DevOps verifies hosted repos & protected branches |
| CI/CD procedures and artifact evidence | module03/, module04/, module06/, module09/, evidence/ | DevOps/Security verifies real CI/OIDC, Docker, ECR signing |
| Access matrix / security | ACCESS-MATRIX.md, module07/ | Security approves IAM, RBAC, secrets, TLS, denial checks |
| Deployment / database/integrations | module05/, module06/, module08/, module09/ | Platform/DBA/Data engineer validates secure DEV, QA/PROD design |
| Release and smoke, rollback | module09/RECOVERY-RUNBOOK.md and labs 33–36 | QA/Release/SRE verify signed approval, smoke, restore |
| Monitoring and alerting | module10/OBSERVABILITY.md; monitoring IaC | SRE verifies real signals, dashboards and notification |
| Troubleshooting and incident | TROUBLESHOOTING.md, FAULT-ROADMAP.csv | Incident lead validates on-call routing and drills |
| Agile and KPI | JIRA.csv, DELIVERY-TRACKER.xlsx, module10/AGILE-DELIVERY.md | PO maps real work and KPI evidence |
| Cost / cleanup | COST-ESTIMATION.md, module10/INFRASTRUCTURE-CICD.md | FinOps/Cloud owner approves costs and cleanup |
| Evidence register | evidence/module01–10, coverage matrix | QA distinguishes real proof from fixtures |
| Knowledge transfer | sessions below | Teams acknowledge ability to operate |

## Knowledge-transfer agenda
1. Architecture and trust boundaries; demo local app, inspect three independent repos.
2. PR validation and artifact metadata/signature, GitOps digest promotion and protected approval. Simulate rejected PR/lock; no live prod changes.
3. Pod Identity, app auth, secrets, DB migrations, paid probes; review rollback incompatibility/external outage.
4. Dashboard and actual sandbox evidence when available, incident exercise F11/F40, on-call routing.
5. Terraform saved plan, guard negative test, locked state and recovery, backlog and KPI methodology, cost cleanup and signoff.

## Final external go/no-go checklist
- [ ] Cloud Architect: sandbox account, ownership, limits, networking and domain.
- [ ] DevOps: actual hosted Bitbucket PR/CI, OIDC scoped trust, immutable ECR digests with actual vulnerability/SBOM/signature gates.
- [ ] Platform: network/RBAC, independent Argo CMP and policy, private API, load and health testing.
- [ ] Security: SSO/session auth, workload identity, scoped secrets/KMS, TLS and QA/PROD isolation.
- [ ] DBA/Data: isolated PostgreSQL migrations, Aurora IAM, S3/Bedrock and Databricks validation, quotas, backup/PITR restore.
- [ ] QA: mandatory 25 cases and negative tests, evidence tied to release.
- [ ] SRE: dashboards/alert subscription, measured cloud drills, RTO/RPO agreed/tested, on-call.
- [ ] Release Manager/PO: distinct approval roles, change window, signed evidence, full Argo sync, recovery verification.
- [ ] FinOps: actual cost reviewed; cleanup and retention approved.

## Sign-off register (blank until actual acceptance)
| Role | Name / approval ref | UTC date | Status / open issues |
|---|---|---|---|
| Cloud Architect | | | Pending |
| Technical Lead | | | Pending |
| DevOps/Platform | | | Pending |
| Security Engineer | | | Pending |
| Database/Data Engineer | | | Pending |
| QA Engineer | | | Pending |
| SRE | | | Pending |
| Release Manager | | | Pending |
| Product Owner | | | Pending |

## Cost guardrail
Monitoring root creates one log group (14-day retention), one encrypted SNS topic, one dashboard and five alarms. Up to 21 custom metric series in DEV (3 × 2 request services, plus 3 × 5 integration labels). Actual emitted combinations determine bills. Native service metrics, Container Insights/OTel/Logs ingestion/query/storage, SNS delivery, KMS and S3 state storage/requests vary; Bedrock and Databricks probes incur potential charges. No assumed free tier or fixed pricing. Use AWS Pricing Calculator (us-east-1) and Databricks workspace pricing based on measured volume, retention and sampling; get budget approval and teardown schedule. No paid resource created by M10 local validation.
