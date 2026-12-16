# LAB 02 — End-to-End Enterprise CI/CD Architecture

1. Lab number and title: LAB 02 — End-to-End Enterprise CI/CD Architecture

2. Corresponding infographic: INF-02; source pages 02.

## 3. Business problem

Direct deployment from source pipeline bypasses desired-state review and makes rollback harder.

## 4. Technical objectives

Define independent CI, artifact registry, GitOps CD, same-digest promotion, trust boundaries and failure stop conditions.

## 5. Technologies covered

Bitbucket Pipelines, Docker, ECR, AWS OIDC/STS, Kustomize, Argo CD, EKS, automated tests and security tooling.

## 6. Architecture diagram

See ../diagrams/cicd.mmd. All cloud delivery components are conceptual proposed until validated.

## 7. Application or process flow diagram


```mermaid
flowchart LR
 Commit --> PR --> CI --> Scan --> ECR --> GitOpsPR --> ArgoCD --> EKS --> Smoke
 Scan -->|Fail| Stop[Block promotion]
```


## 8. Sequence diagram


```mermaid
sequenceDiagram
 participant C as Bitbucket CI
 participant S as AWS STS
 participant R as ECR
 participant G as GitOps repository
 participant A as Argo CD
 C->>S: Assume role via OIDC
 S-->>C: Temporary credentials
 C->>R: Push scanned artifacts
 R-->>C: Image digest
 C->>G: Propose digest PR
 A->>G: Read approved revision
 A->>A: Reconcile live state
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
cat docs/diagrams/cicd.mmd
cat docs/LAB-ROADMAP.md
python3 -c 'import csv; r=list(csv.DictReader(open("docs/COVERAGE-MATRIX.csv"))); assert len(r)==40; print("40 planned labs")'
```


## 16. Complete implementation code

Use the supplied diagram sources and initial app pilot. Model release metadata fields (issue, commit, build, UI digest, API digest, GitOps commit, Argo revision) before implementing CI in LAB 14.

## 17. Configuration files

docs/diagrams/cicd.mmd; docs/COVERAGE-MATRIX.csv.

## 18. Deployment instructions

Review the process as developer, QA, release manager and platform engineer. Choose DEV automatic, QA controlled, PROD manual approval with same artifact digests.

## 19. Expected outputs

Trace all transitions and stop conditions; output 40 planned labs. No pipeline or deployment is running yet.

## 20. Positive test scenarios

Walk fictional commit through separate UI/API builds, scan pass, ECR publication, GitOps PR and approved sync; record the release metadata.

## 21. Negative test scenarios

Assume failed scan or missing QA approval: prove the planned flow has no authorized route to production; actual enforcement tested in labs 14–15 and 23.

## 22. Security validation

Confirm CI role no direct EKS deployment privileges, GitOps repo read by Argo, node role pulls images, workload identity independent.

## 23. Troubleshooting exercises

If artifact tag changes, use a digest-pinned release and compare registry and deployment digest rather than assuming tag equality.

## 24. Cleanup instructions

Stop local service using Ctrl+C if started. No cloud resources should be created in this lab; don't destroy shared infrastructure. Remove temporary inventory from public paths; keep redacted evidence privately.

## 25. Estimated infrastructure cost

USD $0 incremental AWS resource creation for read-only design/local checks. Existing sandbox resources may incur ongoing charges; see COST-ESTIMATION.md and obtain budget before creation.

## 26. Interview questions and winning answers

Q: Why CI and CD separate? A: CI creates verified immutable artifacts; GitOps CD reconciles approved declarative configuration and preserves auditable deployment decisions.

## 27. Acceptance criteria

Review flow includes CI/registry/GitOps/runtime boundaries, separate image digests, failure gates, approvals, rollback and monitoring.

## 28. Definition of Done

Acceptance criteria reviewed; evidence linked; no credentials in evidence; unknowns and risks recorded; owner signs off before progressing. No passing claim without measured evidence.

## 29. Evidence collection checklist

Record date/time, sandbox alias only, command exit status, diagram/version, sanitized output and reviewer decision. If unavailable record blocked and why. Avoid secrets, account IDs and real customer data.

## 30. Lab completion checklist

[ ] Read references [ ] Run permitted procedure [ ] Capture positive/negative results [ ] Address blockers [ ] Review owner/approver [ ] Update coverage matrix [ ] Complete cleanup.

