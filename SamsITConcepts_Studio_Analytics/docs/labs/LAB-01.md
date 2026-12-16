# LAB 01 — Current-State and Target-State Architecture

1. Lab number and title: LAB 01 — Current-State and Target-State Architecture

2. Corresponding infographic: INF-01; source pages 01.

## 3. Business problem

Production reference exists but the student needs an isolated greenfield or approved reuse sandbox, not an assumed clone.

## 4. Technical objectives

Identify account, VPC, subnets, edge components, compute, runtime dependencies, user and machine identities. Separate existing facts from proposed and unknown settings.

## 5. Technologies covered

AWS Route 53, ALB, ACM, WAF, VPC, NAT, EKS, ECR, Aurora, Secrets Manager, SSM, S3, Bedrock, Databricks, CloudWatch, Google OIDC, Argo CD.

## 6. Architecture diagram

See ../diagrams/aws.mmd and ../ARCHITECTURE.md. Label current source and capstone target separately.

## 7. Application or process flow diagram


```mermaid
flowchart LR
 A[Reference source] --> B[Extract requirements]
 B --> C[Sandbox target]
 C --> D[Owner and budget review]
```


## 8. Sequence diagram


```mermaid
sequenceDiagram
 participant U as Browser
 participant D as DNS
 participant L as HTTPS ALB
 participant N as Next.js
 participant A as Private FastAPI
 U->>D: Resolve
 D-->>U: Address
 U->>L: TLS request
 L->>N: Frontend target
 N->>A: Server-side request
 A-->>N: Response
```


## 9. Prerequisites

Extract the capstone; Git Bash/macOS/Linux shell, Python 3.12 and text editor. For cloud checks obtain a named, read-only sandbox profile and confirmed account identifier. No company production access.

## 10. Required permissions

None for local work. Any AWS investigation must be scoped to explicitly approved sandbox inventory/list/describe actions; platform or Jira responsibilities require owner approval.

## 11. AWS Management Console navigation

Only in approved sandbox: select us-east-1; EKS → Clusters; VPC → Your VPCs/Subnets/Route tables; EC2 → Load Balancers; ECR → Repositories; RDS → Databases. Record existence and ownership, not sensitive values. UI labels may vary.

## 12. Bitbucket Console navigation

Workspace settings → repositories and user/group access; inspect Pipelines and branch restrictions on a training repo if available. Do not add or alter production permissions.

## 13. Argo CD UI navigation

If already authorized in sandbox: Applications → choose training app → details, Sync Status, Health, resource tree and history. Do not click Sync for an unknown target.

## 14. Databricks Console navigation

In approved learning workspace: SQL Warehouses; Catalog Explorer; Serving / AI Gateway if enabled; workspace permissions. Verify entitlement and ownership, never retrieve production secrets.

## 15. Complete CLI commands


```sh
bash samsitconcepts-studio-analytics/scripts/preflight.sh
cat docs/ARCHITECTURE.md
cat docs/DISCOVERY.csv
```


## 16. Complete implementation code

Create the target drawing using the provided Mermaid source; update only confirmed sandbox facts in a separate working copy. No infrastructure creation code belongs in this lab.

## 17. Configuration files

docs/diagrams/aws.mmd; docs/DISCOVERY.csv; docs/COST-ESTIMATION.md.

## 18. Deployment instructions

From extracted capstone root run the preflight, inspect architecture, decide profile A/B/C. Mark unknowns and review with cloud owner.

## 19. Expected outputs

Preflight lists installed and missing tools; diagram routes only UI through ALB, API is internal. No cloud changes.

## 20. Positive test scenarios

Trace browser→DNS resolution→ALB→UI→ClusterIP backend→private Aurora. Confirm independent Databricks/Bedrock integrations.

## 21. Negative test scenarios

Attempt to find a proposed direct public FastAPI route in the architecture; if any is found, mark design rejected and remove it.

## 22. Security validation

Verify route boundaries, TLS, WAF association, separate identities and absence of embedded credentials. Treat network policy and database SG as proposed.

## 23. Troubleshooting exercises

If AWS permissions/network unavailable, choose Profile A and mark cloud facts unvalidated. Never substitute actual production for missing sandbox.

## 24. Cleanup instructions

Stop local service using Ctrl+C if started. No cloud resources should be created in this lab; don't destroy shared infrastructure. Remove temporary inventory from public paths; keep redacted evidence privately.

## 25. Estimated infrastructure cost

USD $0 incremental AWS resource creation for read-only design/local checks. Existing sandbox resources may incur ongoing charges; see COST-ESTIMATION.md and obtain budget before creation.

## 26. Interview questions and winning answers

Q: Why keep FastAPI private? A: Sole ingress to UI reduces public attack surface while service-side auth and network policy enforce authorized calls. DNS is resolution, not HTTP routing.

## 27. Acceptance criteria

Diagram labels source vs proposed; private API and separate external/identity/deployment paths; profiles and ownership assumptions reviewed.

## 28. Definition of Done

Acceptance criteria reviewed; evidence linked; no credentials in evidence; unknowns and risks recorded; owner signs off before progressing. No passing claim without measured evidence.

## 29. Evidence collection checklist

Record date/time, sandbox alias only, command exit status, diagram/version, sanitized output and reviewer decision. If unavailable record blocked and why. Avoid secrets, account IDs and real customer data.

## 30. Lab completion checklist

[ ] Read references [ ] Run permitted procedure [ ] Capture positive/negative results [ ] Address blockers [ ] Review owner/approver [ ] Update coverage matrix [ ] Complete cleanup.

