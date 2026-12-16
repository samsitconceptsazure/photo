# LAB 04 — Access Governance and Responsibility Matrix

1. Lab number and title: LAB 04 — Access Governance and Responsibility Matrix

2. Corresponding infographic: INF-04; source pages 04.

## 3. Business problem

Shared long-lived AWS keys and excessive roles violate segregation and make release provenance unreliable.

## 4. Technical objectives

Assign humans, Bitbucket CI, Terraform automation, Argo CD, image pull, UI, API, migrations, Google users and Databricks principals independent responsibilities; define access lifecycle.

## 5. Technologies covered

IAM/STS, RBAC, OIDC, Pod Identity, ECR, EKS, Argo CD, Aurora, Secrets Manager, SSM, Databricks permissions, CloudWatch.

## 6. Architecture diagram

See ../ACCESS-MATRIX.md and ../diagrams/pod-identity.mmd. Role names and scopes are proposals.

## 7. Application or process flow diagram


```mermaid
flowchart LR
 Request --> Approval --> Provision --> Validate --> Review --> Revoke
```


## 8. Sequence diagram


```mermaid
sequenceDiagram
 participant U as Requester
 participant O as Owner
 participant S as Security
 participant P as Provisioner
 U->>O: Scope and justification
 O->>S: Review segregation
 S-->>P: Approved scope
 P-->>U: Temporary approved access
 U->>P: Positive and negative validation
 P->>P: Periodic review and revoke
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
cat docs/ACCESS-MATRIX.md
# Only with approved sandbox session:
# aws sts get-caller-identity
# with verified sandbox kubectl context and namespace:
# kubectl auth can-i get pods -n ui-dev
# kubectl auth can-i create deployments -n ui-prod
```


## 16. Complete implementation code

Use matrix as role design. Write a request for every needed identity: principal, target, actions, resource scope, reason, duration, approver, expected deny. IAM policies implemented in labs 13/25; no fabricated permissions.

## 17. Configuration files

docs/ACCESS-MATRIX.md; docs/DISCOVERY.csv.

## 18. Deployment instructions

Have owners review training role matrix; confirm Bitbucket CI only publishes artifacts/proposes PR. Confirm production access requires approval and role separation. Validate permitted/denied actions later after provisioning.

## 19. Expected outputs

Approved matrix, access request and review record. No actual privileged role is created now.

## 20. Positive test scenarios

Role design: CI ECR publish and approved Git PR rights, Argo restricted destination; API only authorized data services. Reviewer approves independently.

## 21. Negative test scenarios

Reject request for permanent AWS keys, unrestricted prod kubectl or API master password; record rationale. Actual deny test after role provisioning.

## 22. Security validation

Review temporary credentials, no secret values in logs, scoped repository/environment restrictions, distinct machine and human principals.

## 23. Troubleshooting exercises

If one account owner must act in several roles during learning, simulate separation with distinct sessions and recorded approvals; don't misrepresent it as independently enforced enterprise segregation.

## 24. Cleanup instructions

Stop local service using Ctrl+C if started. No cloud resources should be created in this lab; don't destroy shared infrastructure. Remove temporary inventory from public paths; keep redacted evidence privately.

## 25. Estimated infrastructure cost

USD $0 incremental AWS resource creation for read-only design/local checks. Existing sandbox resources may incur ongoing charges; see COST-ESTIMATION.md and obtain budget before creation.

## 26. Interview questions and winning answers

Q: What distinguishes OIDC CI and Pod Identity? A: CI assumes a scoped role via external identity token for artifact publication; Pod Identity associates a Kubernetes service account with runtime IAM credentials.

## 27. Acceptance criteria

All ten machine/human identity types documented; role/systems matrix, lifecycle, least privilege, production gates and revocation reviewed.

## 28. Definition of Done

Acceptance criteria reviewed; evidence linked; no credentials in evidence; unknowns and risks recorded; owner signs off before progressing. No passing claim without measured evidence.

## 29. Evidence collection checklist

Record date/time, sandbox alias only, command exit status, diagram/version, sanitized output and reviewer decision. If unavailable record blocked and why. Avoid secrets, account IDs and real customer data.

## 30. Lab completion checklist

[ ] Read references [ ] Run permitted procedure [ ] Capture positive/negative results [ ] Address blockers [ ] Review owner/approver [ ] Update coverage matrix [ ] Complete cleanup.

