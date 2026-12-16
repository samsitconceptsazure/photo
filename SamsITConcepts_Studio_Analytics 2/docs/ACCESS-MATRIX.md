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
