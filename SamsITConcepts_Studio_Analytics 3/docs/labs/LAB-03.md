# LAB 03 — Infrastructure Discovery and Gap Analysis

1. Lab number and title: LAB 03 — Infrastructure Discovery and Gap Analysis

2. Corresponding infographic: INF-03; source pages 03.

## 3. Business problem

Unknown resource ownership and gaps can cause unsafe or duplicated infrastructure creation.

## 4. Technical objectives

Gather local tools and authorized sandbox inventory; document Existing, Proposed, Requires Validation, and Action Required.

## 5. Technologies covered

AWS CLI, kubectl, Argo CLI, Bitbucket administration, Terraform ownership, VPC/EKS/ECR/IAM/Aurora/Databricks.

## 6. Architecture diagram

See ../diagrams/aws.mmd and ../DISCOVERY.csv; diagram is conceptual until inventory reviewed.

## 7. Application or process flow diagram


```mermaid
flowchart LR
 Inventory --> RepoAssessment --> GitOpsAssessment --> SecurityReview --> GapRegister
```


## 8. Sequence diagram


```mermaid
sequenceDiagram
 participant E as Engineer
 participant S as STS
 participant I as Read-only APIs
 E->>S: GetCallerIdentity
 S-->>E: Account
 E->>E: Compare with approved account
 E->>I: List/Describe only on match
 I-->>E: Inventory
 E->>E: Sanitize and record gaps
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
bash samsitconcepts-studio-analytics-infra/scripts/discover.sh
# Optional after approval; set locally, never commit:
# export AWS_PROFILE=<approved-profile> EXPECTED_SANDBOX_ACCOUNT=<approved-12-digit-id>
# bash samsitconcepts-studio-analytics-infra/scripts/discover.sh --read-only
# after verifying training context: kubectl config current-context; kubectl get namespaces
# after approved Argo login: argocd app list
```


## 16. Complete implementation code

Read scripts/discover.sh in infra repo; it checks exact sandbox account before listing. Never run against unrestricted credentials. Additional read-only queries can be performed by owners with their own scope.

## 17. Configuration files

docs/DISCOVERY.csv; infra/scripts/discover.sh; evidence/preflight.txt; evidence/discovery-dry-run.txt.

## 18. Deployment instructions

Copy discovery register to private workspace; gather available facts; record unknowns/ownership/entitlements and action. If account differs stop. Read-only only.

## 19. Expected outputs

Default prints no-cloud message, local preflight prints availability. Optional AWS queries may return resource lists or AccessDenied; both need redacted evidence.

## 20. Positive test scenarios

Default no-cloud run returns without network; authorized sandbox match produces read-only inventory.

## 21. Negative test scenarios

Without AWS_PROFILE or EXPECTED_SANDBOX_ACCOUNT, read-only mode must stop. Test locally with env -u EXPECTED_SANDBOX_ACCOUNT; do not invent real IDs.

## 22. Security validation

Validate scope; record state bucket ownership and import decisions. Don't read secret values or credentials. Never apply/import/modify resources yet.

## 23. Troubleshooting exercises

AccessDenied: capture action and context, ask specific owner for minimal read role, do not request broad admin. For missing CLI, record blocker and install approved version.

## 24. Cleanup instructions

Stop local service using Ctrl+C if started. No cloud resources should be created in this lab; don't destroy shared infrastructure. Remove temporary inventory from public paths; keep redacted evidence privately.

## 25. Estimated infrastructure cost

USD $0 incremental AWS resource creation for read-only design/local checks. Existing sandbox resources may incur ongoing charges; see COST-ESTIMATION.md and obtain budget before creation.

## 26. Interview questions and winning answers

Q: Why discovery before Terraform? A: Existing resources may belong to another state or team; import and ownership review prevent destructive plans and drift.

## 27. Acceptance criteria

Gap register covers each required service, source control, state ownership, environments, existing deployment process and dependencies, with owners/actions.

## 28. Definition of Done

Acceptance criteria reviewed; evidence linked; no credentials in evidence; unknowns and risks recorded; owner signs off before progressing. No passing claim without measured evidence.

## 29. Evidence collection checklist

Record date/time, sandbox alias only, command exit status, diagram/version, sanitized output and reviewer decision. If unavailable record blocked and why. Avoid secrets, account IDs and real customer data.

## 30. Lab completion checklist

[ ] Read references [ ] Run permitted procedure [ ] Capture positive/negative results [ ] Address blockers [ ] Review owner/approver [ ] Update coverage matrix [ ] Complete cleanup.

