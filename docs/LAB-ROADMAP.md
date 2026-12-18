# 40-lab implementation roadmap

All labs extend one capstone. Dates, issue IDs and statuses are proposed. Detailed per-lab acceptance, CLI and code are added by module. Current release includes modules 01–10 (LAB01–40); see COVERAGE-MATRIX.csv for evidence status. Actual external procedures remain pending.

## Module 01

### LAB 01 — Current-State and Target-State Architecture
- Outcome: Map existing vs proposed boundaries and private API.
- Technologies: AWS VPC, Route 53, ALB, ACM, WAF, EKS, Aurora, ECR, S3, Bedrock, Databricks.
- Target paths: docs/ARCHITECTURE.md; docs/diagrams/aws.mmd.
- Exercise: Review topology; verify public route reaches only UI.
- Exit evidence: Signed topology and documented unknowns.

### LAB 02 — End-to-End Enterprise CI/CD Architecture
- Outcome: Explain commit-to-release and failure gates.
- Technologies: Bitbucket, Docker, ECR, GitOps, Argo CD, K8s.
- Target paths: docs/diagrams/cicd.mmd.
- Exercise: Trace a fictional commit through same digests; confirm no CI-to-EKS prod path.
- Exit evidence: Reviewed flow and trust boundary.

### LAB 03 — Infrastructure Discovery and Gap Analysis
- Outcome: Inventory sandbox and confirm ownership before changes.
- Technologies: AWS CLI, kubectl, argocd, Bitbucket administration, Terraform.
- Target paths: samsitconcepts-studio-analytics-infra/scripts/discover.sh; docs/DISCOVERY.csv.
- Exercise: Run local preflight; optional read-only AWS discovery.
- Exit evidence: Redacted inventory, gap register.

### LAB 04 — Access Governance and Responsibility Matrix
- Outcome: Propose identity roles and segregation.
- Technologies: IAM, AWS STS, Bitbucket, EKS RBAC, Argo, Aurora, SSM, Databricks.
- Target paths: docs/ACCESS-MATRIX.md.
- Exercise: Approve access request; test unauthorized role denial later.
- Exit evidence: Reviewed role matrix.

## Module 02

### LAB 05 — Bitbucket Repository Organization
- Outcome: Create separate app, GitOps and infra repos.
- Technologies: Git, Bitbucket Cloud, private repos.
- Target paths: all three directories.
- Exercise: Create remote repos, set role permissions, commit independently.
- Exit evidence: Repo settings and commit hashes.

### LAB 06 — Git Branching and Pull Request Governance
- Outcome: Protected main and peer review.
- Technologies: Git, Bitbucket PR, branch protection, hotfix.
- Target paths: app/docs/BRANCHING.md.
- Exercise: Open PR with passing and failing gates; test blocked merge.
- Exit evidence: PR and branch rules evidence.

### LAB 07 — End-to-End Release Traceability
- Outcome: Tie Jira issue to deployed image and revision.
- Technologies: SemVer, Git SHA, build number, digest, release metadata.
- Target paths: app/scripts/release-metadata.sh.
- Exercise: Build release.env and verify metadata chain.
- Exit evidence: Sanitized release record.

### LAB 08 — GitOps Repository and Configuration Governance
- Outcome: Git desired state and drift handling.
- Technologies: Git, Kustomize, GitOps PR, reviewer controls.
- Target paths: gitops/base; gitops/overlays.
- Exercise: Review proposed PR; ensure prod overlay protected.
- Exit evidence: Git diff/review and revert.

## Module 03

### LAB 09 — Next.js Production Container Lifecycle
- Outcome: Standalone multi-stage non-root UI image.
- Technologies: Next.js, npm ci, TypeScript, ESLint, tests, Docker.
- Target paths: app/frontend/Dockerfile; app/frontend/package-lock.json.
- Exercise: Build image, inspect user, health on 3000; server-only API config.
- Exit evidence: Build logs, lock, scan and smoke.

### LAB 10 — FastAPI Production Container Lifecycle
- Outcome: Non-root private API with health/version.
- Technologies: Python, Uvicorn, Ruff, pytest, locked deps, Docker.
- Target paths: app/backend/Dockerfile; app/backend/tests.
- Exercise: Build and scan; probe 8000; negative input test.
- Exit evidence: Test report, digest, scan.

### LAB 11 — Secure Amazon ECR Artifact Management
- Outcome: Separate UI/API repos and retained approved digests.
- Technologies: ECR, IAM, immutable tags, lifecycle, encryption, scans.
- Target paths: infra/modules/ecr.
- Exercise: Push immutable tags; reject overwrite; verify digest and pull role.
- Exit evidence: ECR lifecycle/policy evidence.

## Module 04

### LAB 12 — Secure Container Software Supply Chain
- Outcome: Trusted pinned base and no unapproved critical vulnerabilities.
- Technologies: Trivy, Syft, Cosign, SBOM, provenance, signature policy.
- Target paths: app/security; app/scripts/sign.sh.
- Exercise: Scan, create SBOM, sign registry digest; reject invalid signature.
- Exit evidence: SBOM, scan, verification output.

### LAB 13 — Passwordless Bitbucket AWS OIDC Authentication
- Outcome: Short-lived CI identity and repo/env restriction.
- Technologies: Bitbucket OIDC, IAM trust, STS, ECR.
- Target paths: infra/modules/ci-oidc.
- Exercise: Allowed repo assumes role; wrong claims denied; no static keys.
- Exit evidence: Trust policy and sanitized role result.

### LAB 14 — Automated Bitbucket CI Pipeline
- Outcome: Parallel PR checks; protected main publication.
- Technologies: Bitbucket Pipelines, cache, test reports, Docker, ECR, artifacts.
- Target paths: app/bitbucket-pipelines.yml.
- Exercise: Exercise failure gate and successful artifact build; capture digests.
- Exit evidence: Pipeline logs and release metadata.

### LAB 15 — Shift-Left DevSecOps Controls
- Outcome: Block unapproved risk; exception with expiry.
- Technologies: Gitleaks, Semgrep, Trivy, Checkov, Kubeconform, Conftest/OPA, ZAP, Cosign.
- Target paths: app/security; infra/security.
- Exercise: Insert harmless synthetic violation; fail gates; approved exception review.
- Exit evidence: Policy reports and remediation.

## Module 05

### LAB 16 — Immutable Artifact Promotion Strategy
- Outcome: Promote same frontend/backend digest.
- Technologies: ECR digest, Kustomize, ConfigMaps, SSM, Secrets.
- Target paths: gitops/scripts/promote.sh.
- Exercise: Compare SHA-256 across approved overlays.
- Exit evidence: Git diffs and runtime digests.

### LAB 17 — Kubernetes Application Deployment
- Outcome: Deploy UI publicly, backend privately.
- Technologies: EKS, VPC, ALB, Ingress, ServiceAccount, Deployment, ClusterIP, ECR.
- Target paths: infra/modules/eks; gitops/base.
- Exercise: Argo reconcile; verify service types and images.
- Exit evidence: Pod, service and ingress evidence.

### LAB 18 — Secure Application Networking
- Outcome: Server-side API forwarding; no public API.
- Technologies: Kubernetes DNS, NetworkPolicy, SG, NAT, TLS.
- Target paths: gitops/base/network; infra/modules/network.
- Exercise: Allow UI->API; deny unauthorized namespace; validate NAT.
- Exit evidence: Connectivity and denied-path tests.

### LAB 19 — EKS Reliability and Self-Healing
- Outcome: Replace failed pods; keep ready replicas.
- Technologies: Probes, HPA, PDB, resources, rolling, AZs.
- Target paths: gitops/base/reliability.
- Exercise: Kill sandbox pod; load test; rolling observation.
- Exit evidence: Events, readiness, measured capacity.

### LAB 20 — Kustomize Configuration Management
- Outcome: Reuse base with independent env values.
- Technologies: Kustomize base, overlays, config/secret refs.
- Target paths: gitops/overlays/{dev,qa,prod}.
- Exercise: Build and validate 3 overlays; assert same digests.
- Exit evidence: Rendered manifest validation.

## Module 06

### LAB 21 — Argo CD Continuous Deployment Architecture
- Outcome: Restricted destination and read-only Git credentials.
- Technologies: Argo CD repo server/controller/API, AppProjects, RBAC.
- Target paths: gitops/argocd.
- Exercise: Register repo and sync approved app; deny other namespaces.
- Exit evidence: App health, tree, repo policy.

### LAB 22 — GitOps Reconciliation and Drift Detection
- Outcome: Authorized demonstration of manual config drift.
- Technologies: Argo sync, drift, pruning, self-heal.
- Target paths: gitops/argocd; gitops/scripts/drift-demo.sh.
- Exercise: Patch test resource then observe OutOfSync and reconcile.
- Exit evidence: Before/after state and events.

### LAB 23 — Controlled Multi-Environment Promotion
- Outcome: DEV auto, controlled QA and PROD approval.
- Technologies: Argo, DEV/QA/PROD overlays, approvals.
- Target paths: gitops/scripts/promote.sh.
- Exercise: Fail DEV smoke and stop; pass QA then approve prod.
- Exit evidence: PR history, digest equality.

### LAB 24 — Argo CD Sync Waves and Deployment Sequencing
- Outcome: Separate prerequisites; migration fail stops rollout.
- Technologies: PreSync Job, sync waves, readiness, PostSync.
- Target paths: gitops/base/migration; gitops/argocd.
- Exercise: Run intentionally failed sandbox migration; no new pods.
- Exit evidence: Job logs, Argo event sequence.

## Module 07

### LAB 25 — EKS Pod Identity and Workload Authentication
- Outcome: Scoped app/migration roles separate from CI and image pulls.
- Technologies: ServiceAccount, Pod Identity agent, EKS Auth, IAM.
- Target paths: infra/modules/identity; gitops/base/serviceaccounts.
- Exercise: Check permitted calls and denied unapproved actions.
- Exit evidence: Association and caller role evidence.

### LAB 26 — Secrets and Runtime Configuration Management
- Outcome: Read references at runtime; no plaintext secret.
- Technologies: Secrets Manager, SSM, KMS, rotation, audit.
- Target paths: app/backend/app/config.py; infra/modules/config.
- Exercise: Retrieve permitted config; deny another secret; scan logs.
- Exit evidence: Redacted evidence.

### LAB 27 — Aurora PostgreSQL IAM Authentication
- Outcome: Fresh IAM tokens for connections; no master secret.
- Technologies: Aurora, rds-db:connect, TLS, token pool, SQL grants.
- Target paths: infra/modules/aurora; app/backend/app/db.py.
- Exercise: Connect and CRUD with app role; deny migration privilege.
- Exit evidence: TLS verification and SQL permissions.

### LAB 28 — End-to-End Application Security Architecture
- Outcome: Authenticate and authorize sessions; layered isolation.
- Technologies: Google OIDC, WAF, HTTPS, SG, NetworkPolicy, encrypted data.
- Target paths: app/auth; infra/modules/edge; gitops/base/network.
- Exercise: Valid/invalid login, expired session, WAF test, private API.
- Exit evidence: Security evidence and trace.

## Module 08

### LAB 29 — Automated Aurora Database Migration Pipeline
- Outcome: Backwards-compatible schema changes and recovery assessment.
- Technologies: Alembic, migration role/locking, PreSync, expand-contract.
- Target paths: app/backend/alembic; gitops/base/migration.
- Exercise: Migrate disposable Postgres, fail migration, verify compatible image rollback.
- Exit evidence: Migration history, backup readiness.

### LAB 30 — Amazon S3 and Bedrock Integration Validation
- Outcome: Upload/download, independently call approved model.
- Technologies: Boto3, S3 versioning, encryption, Bedrock Runtime.
- Target paths: app/backend/app/integrations/aws.py; infra/modules/s3.
- Exercise: Test synthetic object, denied path, model timeout/throttle.
- Exit evidence: Object versions and redacted calls.

### LAB 31 — Databricks SQL Warehouse Integration
- Outcome: Create synthetic data and read-only app reporting.
- Technologies: Delta, Unity Catalog, OAuth, SQL warehouse, Gold/Silver.
- Target paths: app/databricks; app/backend/app/integrations/sql.py.
- Exercise: Compare query result to seeded values; deny write.
- Exit evidence: Warehouse results and permissions.

### LAB 32 — Databricks AI Gateway Integration
- Outcome: Independent LLM integration; validate responses.
- Technologies: Databricks AI Gateway, OAuth, serving endpoint, LLM_BASE_URL.
- Target paths: app/backend/app/integrations/ai.py.
- Exercise: Pass inference; invalid auth/input; simulate upstream outage.
- Exit evidence: Safe request outcome and metrics.

## Module 09

### LAB 33 — Complete Automated CI/CD Testing Strategy
- Outcome: All 25 scenarios mandatory for applicable profile.
- Technologies: unit, integration, contract, E2E, DAST, regression, smoke, performance.
- Target paths: app/tests; docs/TEST-SCENARIOS.csv.
- Exercise: Run suites and stop prod on failed required test.
- Exit evidence: Test report per ID and revision.

### LAB 34 — Production Release Approval and Governance
- Outcome: Separate technical/business approval and release window.
- Technologies: Jira release, approved GitOps PR, QA, security, SRE.
- Target paths: gitops/docs/RELEASE.md.
- Exercise: Rejected approval blocks production sync.
- Exit evidence: Approvals and linked release record.

### LAB 35 — Production Deployment and Smoke Testing
- Outcome: Measure old/new capacity and critical integrations.
- Technologies: Argo, migration, rolling update, ALB, HTTPS, CloudWatch.
- Target paths: gitops/base/smoke; app/scripts/smoke.sh.
- Exercise: Sync approved revision, verify digest and safe smoke.
- Exit evidence: Deployment history and timings.

### LAB 36 — CI/CD Rollback and Recovery
- Outcome: Separate app/config/data/external recovery.
- Technologies: Git revert, ECR retention, Aurora PITR, S3 versions.
- Target paths: docs/ROLLBACK.md; docs/DISASTER-RECOVERY.md.
- Exercise: Restore previous approved image only after compatibility review.
- Exit evidence: Recovery timings and smoke verification.

## Module 10

### LAB 37 — End-to-End CI/CD and Application Observability
- Outcome: Release correlation across services.
- Technologies: CloudWatch, Container Insights, OTel, X-Ray, metrics/logs/traces.
- Target paths: infra/modules/monitoring; app/backend/app/telemetry.py.
- Exercise: Trigger synthetic request and verify correlated trace/logs.
- Exit evidence: Dashboard screenshots and trace IDs.

### LAB 38 — CI/CD Alerting and Incident Troubleshooting
- Outcome: 40 isolated fault scenarios with diagnosis.
- Technologies: SNS, alarms, AWS CLI, kubectl, Argo CLI, pipeline logs.
- Target paths: docs/TROUBLESHOOTING.md; app/scripts/faults.
- Exercise: Inject permitted isolated failures; remediate and validate.
- Exit evidence: Incident timelines; prevention notes.

### LAB 39 — Jira Agile Delivery and Engineering KPIs
- Outcome: Build issue map and real metrics formulas.
- Technologies: Jira Epics/Stories/Tasks/Bugs/Subtasks, DORA, Scrum.
- Target paths: docs/JIRA.csv; docs/DELIVERY-TRACKER.xlsx.
- Exercise: Import into sandbox project; validate hierarchy; compute from measured events.
- Exit evidence: Issue export and KPI definitions.

### LAB 40 — Infrastructure Automation and Operational Handover
- Outcome: Protected infrastructure changes and final handover.
- Technologies: Terraform IaC, AWS provider, remote state locking, KMS, scan, drift, approvals.
- Target paths: infra/modules; infra/bitbucket-pipelines.yml; docs/OPERATIONAL-HANDOVER.md.
- Exercise: Review saved plan, controlled sandbox apply, drift detection and cleanup.
- Exit evidence: Plan/apply logs, sign-off and cost review.

Module 04 LAB12–15 now have implementation and manuals. See docs/COVERAGE-MATRIX.csv for actual validation status (live sandbox gates not completed). At Module 04 remaining LAB16–40 were planned. For current M07 status consult COVERAGE-MATRIX.csv.

Module 09 LAB33–36 now delivered with local validation and pending live external gates; see current COVERAGE-MATRIX.csv. LAB37–40 were planned at M09. They are now delivered in Module 10; live acceptance is pending.
