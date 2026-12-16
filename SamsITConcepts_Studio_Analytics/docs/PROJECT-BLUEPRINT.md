# Project blueprint — Studio Analytics
## Business outcome
A fictional photography/retail studio tracks customers, products, orders and sales, ingests permitted documents, analyzes curated sales data and independently calls two generative AI services. The core learning goal is safe release of changes from issue to source commit to immutable artifacts to approved GitOps deployment with health and recovery evidence.

| Capability | Planned implementation | Validation |
|---|---|---|
| Google login/logout, sessions, RBAC | Next.js server-side OIDC, secure HTTP-only session, backend authorization; CSRF protection | valid/invalid/expired sessions; role denial |
| Dashboard | aggregate synthetic sales; server-side request | contract, empty state |
| Customers, products, orders, transactions | FastAPI Pydantic schemas, SQLAlchemy + PostgreSQL transactions; RBAC | CRUD and transaction validation |
| Files | authenticated API, S3 versioned private bucket, size/type controls and safe object keys | upload/download/version recovery, deny |
| Bedrock assistant | boto3 runtime, approved model only, bounded timeout/retry | inference and throttle/deny |
| Databricks reports | SQL warehouse, read-only principal; Bronze/Silver/Gold synthetic Delta tables | query limits, correctness, deny |
| Databricks AI | independently configured LLM_BASE_URL, approved authentication, no implicit Bedrock failover | availability, invalid requests, failure |
| Health and version | startup/liveness/readiness, release commit/build metadata | probe and digest correlation |
| Audit | append-oriented non-sensitive actor/action/outcome/correlation IDs | access, redaction |

Initial starter implements only a read-only synthetic dashboard and basic health/version endpoints (no authentication, persistent data or clouds yet).

## Design constraints
- UI only publicly routable, API private. Next.js server-side forwarding; explicit endpoints, no open proxy. TLS at HTTPS ALB; validate internal TLS requirements.
- CI OIDC only publishes ECR artifacts and opens GitOps PR; production deployment exclusively through Argo CD.
- Each service owns its image. GitOps stores exact digests; no rebuild for promotion. Avoid stage-specific build-time NEXT_PUBLIC values.
- Protected production-simulation overlay; QA regression, security review, DB readiness, signed release evidence, approval, deployment and synthetic smoke.
- Infrastructure owner controls separate Terraform plan/apply and state; adoption needs owner approval/import.
- Reliability gates: probes, capacity requests and limits, HPA, PDB, AZ distribution, graceful termination. Verify rolling availability; no zero downtime guarantee.
- Proposed RTO 30 minutes for app/config recovery; proposed database RPO 5 min and RTO 2 h subject to backup and measured restore. These are training targets, not achieved SLOs.
 
## Technology inventory
| Layer | Tools and technologies | Lab |
|---|---|---|
| Application | Next.js, React, TypeScript, npm, ESLint; Python, FastAPI, Uvicorn, Pydantic, Ruff, pytest, SQLAlchemy, Alembic, PostgreSQL, boto3, Databricks SQL connector, Google OIDC | 09,10,26–33 |
| Edge/network | VPC, public/private subnets, IGW, NAT, routes, SG, Route 53, ACM, WAF, ALB | 01,17,18,28,40 |
| Identity | IAM, STS, CI OIDC provider, Pod Identity associations/agent, EKS Auth, workload roles, human federation, Google OIDC, Databricks OAuth | 04,13,25–28,31,32 |
| Artifacts | Git/Bitbucket Cloud, PR, branch protection, Docker/Compose, multistage, ECR immutable tags and SHA-256 digest, cache, release metadata | 05–16 |
| DevSecOps | Gitleaks, Semgrep, SonarQube optional, Trivy, Syft, SBOM, Cosign, Checkov, Kubeconform, Conftest/OPA, OWASP ZAP, exceptions, signing/verification | 12,15,33 |
| K8s/GitOps | EKS, kubectl, Helm, Kustomize, Argo CD, AppProject/Application, Deployment, ReplicaSet, Service, Ingress, ConfigMap, ServiceAccount, RBAC, NetworkPolicy, Jobs, HPA, PDB, probes, quota, waves/hooks, sync, drift/prune/self-heal | 16–24 |
| Data/AWS | Aurora IAM auth, TLS, migration role, Secrets Manager, SSM, S3, KMS, Bedrock | 25–30 |
| Analytics | Databricks AWS, Delta Lake, Unity Catalog if entitled, Bronze/Silver/Gold, SQL warehouse, service principal OAuth, AI Gateway/model serving where entitled | 31–32 |
| Operations | CloudWatch logs/metrics/alarms/dashboards, Container Insights, structured logs, OTel, X-Ray, SNS, CloudTrail, release correlation, incident response | 35–38 |
| IaC | Terraform AWS provider, modules, state bootstrap, encrypted versioned S3, supported native locking, fmt/validate/plan/import/apply/drift, protected apply | 03,40 |
| Agile | Jira epics, stories, linked tasks, bugs, subtasks, boards, sprints, AC, DoR/DoD, DORA and pipeline KPIs | 04,07,34,39 |

## Stage order
Use 40-row coverage matrix. First design/discovery, source repo safeguards and local functionality. Establish Terraform increments at lab 11 (ECR), 13 (OIDC), 17 (network/EKS), 25 (identity); consolidate in lab 40; don't wait until end. Validate on local kind then sandbox cloud. Approve prerequisites before calling AWS/Databricks.

## Profiles
A: Local Compose + PostgreSQL, local Kubernetes and Argo later.
B: Shared cost-optimized sandbox EKS with isolated environment namespaces ui-dev/api-dev, ui-qa/api-qa, ui-prod/api-prod. Not equivalent to separate AWS accounts; quotas, network policies, roles and data access required.
C: Enterprise reference separate accounts and EKS clusters for environments when approved, private app/data subnets, HA NAT per AZ, TLS, WAF. Each cluster uses ui/api namespaces. Cost example prices one PROD simulation footprint; price DEV/QA separately.

## Evidence and approval
No cloud creation until budget, ownership, CIDR/domain and role approval. Every lab captures sanitized outputs, screenshots, revision and UTC timestamp. DoR: role/prereqs available, risk documented, AC agreed. DoD: code reviewed, checks pass, evidence retained, documentation updated, cost/cleanup addressed.
