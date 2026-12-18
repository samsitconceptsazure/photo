# Proposed access and ownership (not provisioned)
R = read/review; C = controlled write/change through approved workflows; A = approval. Least privilege granted only for specific responsibilities, never blanket admin.
 
| Role | Bitbucket | AWS IAM/ECR | EKS/Argo | Aurora | Secrets/SSM | Databricks | CloudWatch |
|---|---|---|---|---|---|---|---|
| Cloud architect | R/A design | R/A policy | R/A design | R design | R metadata | R design | R |
| DevOps | C app CI | scoped C ECR CI role config | R, C GitOps PR | none | metadata | none | R CI |
| Platform engineer | C infra/GitOps | C approved infra | C cluster bootstrap, RBAC | none | metadata | none | R/C dashboards |
| Security | R/A gates | R/A trust and policy | R/A RBAC | R policy | R metadata | R policy | R audit |
| Developer | C feature PR | none | R DEV | synthetic DEV only | no secret values | synthetic DEV read | R DEV |
| QA | R and test artifacts | R scoped artifact metadata | R QA | approved QA test data | no secret values | QA read | R QA |
| Database engineer | R migration PR | R role policy | R migration jobs | C approved DDL/backup role | restricted admin secret only | none | R DB |
| Data engineer | R data code | none by default | R integration logs | authorized data only | metadata only | C training schema/warehouse | R integration |
| SRE | R/A operational | R, approved break-glass | R, C approved incident | R metrics | no secret values | R service health | C alerts |
| Release manager | A release PR | R digest metadata | A sync release, not unrestricted kubectl | R readiness | no secrets | R readiness | R |

Machine roles separate:
- Human federation / administrator temporary role, scoped break-glass and review.
- CI OIDC role: ECR authorization and selected repository push/read; no prod Kubernetes access.
- Terraform automation: separate scoped plan/apply roles; approvals; state access only managed prefix.
- Argo CD: Git read-only and restricted cluster RBAC/app projects.
- Worker/node: ECR pull identity, no application secret permissions.
- UI Pod Identity only if needed; backend Pod Identity scopes exact S3 prefix, configuration refs, model and DB user.
- Database migration workload role separate from API; schema permissions only as approved.
- Google OIDC application user identity (application RBAC).
- Databricks service principal/OAuth (read-only reports and approved serving scope).

Access lifecycle: request with justification → owner/security approval → provision temporary identity → test positive and negative authorization → repeat review on schedule/role change → revoke and verify deny. Never log secrets or tokens.

Module 04 adds a dedicated proposed CI role: exact Bitbucket repository + deployment OIDC trust, approved sandbox ECR publication/inspection only, KMS signing key only. Separate scoped GitOps repo token in later manual proposal step, no AWS or EKS access. Human approvals and application Pod Identity remain separate. See LAB13/14.


## Module 05
Sandbox operator validates explicit account, cluster ownership, private endpoint and kubeconfig before any reviewed DEV change. CI stays without EKS deployment rights. QA/PROD are review-only; future Argo identity is separate from CI and runtime identity. See LAB17.


## Module 06
Separate source CI, trusted CMP artifact publisher, evidence custodian, platform admin, read-only observer, release operator and Argo Kubernetes controller. Operator has exact project sync rights only QA/PROD; no overrides/update. External actual RBAC and group verification required. See operator runbook.

## Module 07 access additions (proposed)
| Identity | Allowed | Denied / separation |
|---|---|---|
| Platform | Approved IAM role/association, EKS add-on and reviewed CMP | No secret values unless independently authorized |
| Backend workload | Exact AWSCURRENT secret, exact SSM SecureString, one rds-db:connect; scoped KMS decrypt if required | ECR push, EKS deploy, secret write, unrelated DB user, other services |
| Frontend workload | Private backend via network policy | No AWS Pod Identity association |
| DBA | Approved DB role bootstrap and TLS review | No CI or GitOps deployment |
| Edge/security | Approved ALB and Google OAuth settings, policy approval | No application release bypass |
| Argo CD | Reviewed Kubernetes desired state | No CI federation or backend AWS role |

## Module 08 additional separation
| Identity | Allowed | Restricted |
|---|---|---|
| Migration Pod Identity | Exact rds-db:connect for dedicated migration user | No app secret access, S3, model or ECR writes |
| Database migration role | Own dedicated sandbox schema, additive revisions | No master/other schemas, no automatic downgrade |
| API runtime | Read-only synthetic table; exact approved S3 prefix, model and Databricks secret references | No schema/DML grants, bucket delete, arbitrary model or other secrets |
| Databricks SQL SP | CAN USE warehouse and read synthetic Silver/Gold tables | No write or AI endpoint permissions |
| Databricks AI SP | CAN QUERY exact chat endpoint | No warehouse or unrelated model permissions |
| Lab operator | Authorized private exec for explicit synthetic probes | No public paid routes, secrets or shared resources |

## Module 09
Seven distinct approvals: Product Owner business authority, Technical Lead config/artifact, Security scan, QA cases, DBA compatibility/backup, SRE monitoring, Release Manager final release. PR author cannot approve, evidence custodian independent and sole store writer, CI cannot deploy, controlled full-sync broker only (external provisioning required), observer read-only. No ordinary human sync or selective sync.
