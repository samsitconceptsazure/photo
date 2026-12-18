"""Guided session editorial content. Detailed inherited lab manuals remain authoritative."""
# Each block: local sequence, AWS console sequence, CLI, positive/negative, acceptance, cost, cleanup, external gates.
DATA = {
1: dict(local="Review the current-state unknowns and target architecture, then install the pinned application dependencies once. Run the synthetic Next.js/FastAPI app build and health, outage and recovery tests. Record scope, role and dependency decisions in the original discovery/access templates.",
console="AWS Console (approved read-only sandbox role): confirm account and us-east-1; VPC > subnets/route tables; EKS > clusters/networking; EC2 > load balancers/target groups; Route 53 > hosted zones; ACM > certificates; WAF > web ACLs; RDS > databases; ECR > repositories; S3, Secrets Manager, Parameter Store, Bedrock and CloudWatch. Record active, unknown and out-of-scope items separately. Review Databricks and Bitbucket access through their owners. Do not query secret values.",
cli='''bash samsitconcepts-studio-analytics/scripts/preflight.sh
# Read-only discovery only when the sandbox owner authorizes it:
export AWS_PROFILE="studio-lab-sso" EXPECTED_SANDBOX_ACCOUNT="<approved sandbox account>"
export AWS_REGION=us-east-1
aws sts get-caller-identity --profile "$AWS_PROFILE"
bash samsitconcepts-studio-analytics-infra/scripts/discover.sh --read-only
# Review docs/DISCOVERY.csv and docs/ACCESS-MATRIX.md; redact inventory.''',
positive="Both loopback services healthy; UI displays synthetic $773.00 and server-side dependency; three repo boundaries and approved sandbox scope identified.",
negative="Stop only disposable backend; UI degrades and recovers. A mismatched AWS account must stop read-only discovery; no production access.",
accept="Architecture and dependency map, source/target distinction, bounded access matrix and local app health/outage proof. Actual sandbox inventory and owner review separately.",
cost="Local $0 incremental cloud cost. Read-only inventory does not create resources; planned foundation costs and exclusions in docs/COST-ESTIMATION.md.",
cleanup="Stop local app processes if started manually; retain shared dependencies and source. No AWS resource creation in this project.",
gates=["Architecture facts, approved sandbox boundary and topology sign-off","CI/CD trust boundary review (CI has no deploy permission)","Redacted actual inventory and gap register","Role matrix approved by cloud/security owners"]),
2: dict(local="Initialize the three existing folders only if not already independent Git repositories. Run the disposable local bare-repo exercise for protected main, branch changes, release tags and rejected updates. The app, GitOps and infra repositories are never pushed by the runner.",
console="Bitbucket > workspace > create or reuse three PRIVATE repositories with original names. Review Repository settings > branch restrictions, default reviewers, merge checks and deployment settings. Require PR and reviewer, prohibit direct main updates, protect release tags where supported; confirm plan entitlement. Compare repository owner and existing origin before adding.",
cli='''python3 scripts/bootstrap_repositories.py
python3 scripts/bootstrap_repositories.py --apply
# Optional, reviewed origin configuration only (never overwrite):
python3 scripts/bootstrap_repositories.py --workspace "$APPROVED_WORKSPACE" --apply
git -C samsitconcepts-studio-analytics status
git -C samsitconcepts-studio-analytics-gitops remote -v
git -C samsitconcepts-studio-analytics-infra status
# Follow docs/module02/BITBUCKET-SETUP.md for actual commits/PRs.''',
positive="Local independent repositories preserved; feature branch and approved fixture release produce traceable metadata; GitOps PR policy allows correct digest update.",
negative="Fixture direct-main change, forbidden branch, invalid release tag or mismatched origin rejected; do not weaken protections to make a test pass.",
accept="Three private hosted repositories verified externally, actual protected settings, positive and rejected PR evidence; source/commit/build/digest traceability. Local demo is fictional hosted governance.",
cost="Local $0; confirm Bitbucket seat, build minutes and merge-check plan entitlement before hosted setup.",
cleanup="Retain three repos and commit history. Delete only disposable fixture directories if no longer needed; do not delete real repositories or reset branches.",
gates=["Hosted private repos and origin/ownership mapping","Actual protected branch, PR, merge and denial evidence","Approved version/metadata/digest traceability","Protected GitOps repo/configuration review"]),
3: dict(local="Reuse locked dependencies. Build/test frontend and backend host artifacts independently. Optional --docker builds unique local-only image tags and performs isolated Compose smoke; default host mode intentionally does not claim container proof. ECR provisioning/publishing follows the approved sandbox workflow.",
console="AWS Console > ECR > Private registry > repositories: inventory existing prefix and ownership. Inspect encryption, immutable tags, image scanning, lifecycle and tag/digest details. IAM > policies inspect scoped publisher/puller; separate image pull from runtime identity. Approve Terraform changes before apply. No existing repo recreation.",
cli='''# Optional local container exercise using the runner:
./run-module.sh 03 --docker
# ECR operator: use the exact approved sandbox profile and values from LAB11/ECR-RUNBOOK.
aws sts get-caller-identity --profile "$AWS_PROFILE"
aws ecr describe-repositories --profile "$AWS_PROFILE" --region us-east-1
# Only after ownership review: cd to infra/environments/artifacts and follow reviewed plan.
# Use ECR-RUNBOOK.md for actual scoped plan, publication and digest retrieval.''',
positive="Host build, tests and loopback health succeed. Optional Docker UI is loopback-only/non-root and API has no host port. Approved ECR signed/immutable digest recorded.",
negative="Reject wrong repository/account, invalid metadata and tag replacement. No broad IAM, no public API, no credential embedded in images.",
accept="Independent Docker images built and inspected in real optional execution; ECR plan/actual immutable push and digest evidence from authorized owner. Host-only checkpoint does not satisfy live criteria.",
cost="Local $0 AWS; storage GB-month + scan/registry transfer and CI minutes; reuse owned ECR repositories. Use docs/module03/COST-AND-CLEANUP.md.",
cleanup="Retain approved images/digests needed for later modules. Optional runner tags are unique; inspect exact image IDs before manually removing only owned tags. Never prune shared Docker/ECR.",
gates=["Actual frontend Docker build/security/health evidence","Actual backend Docker build/private networking/health evidence","Approved ECR ownership, plan/apply, scan and immutable digest publication"]),
4: dict(local="Keep existing ECR artifacts and dependency locks. Review Bitbucket PR/main pipeline YAML and run source/governance, security-envelope and application validation tests. Exercise signed evidence/tamper rejection fixtures before hosted runner setup.",
console="Bitbucket > Pipelines > Settings enable only approved runner and protected deployment environment; Repository settings > OpenID Connect record issuer/audience/UUIDs. AWS IAM > Identity providers and Roles review exact trust conditions; KMS > signing key verify owner; ECR > approved two repos review scoped actions. In Pipelines > run inspect required gates and artifact evidence; no kubeconfig.",
cli='''# Read-only review:
aws sts get-caller-identity --profile "$AWS_PROFILE"
aws iam list-open-id-connect-providers --profile "$AWS_PROFILE"
# In infra/environments/ci-identity, use LAB13 reviewed variables and saved plan.
# Bitbucket owner runs approved PR/main and guarded release-sandbox steps in UI.
# Do not paste OIDC JWT or run release code using static credentials.
bash scripts/run_module04_tests.sh''',
positive="Source policy, security envelope and required automated checks pass; actual approved CI obtains temporary STS role and verified image pair.",
negative="Reject tampered signature, missing scan evidence, wrong repo/environment subject or forbidden deployment action. Actual scan findings fail policy unless reviewed exception.",
accept="Actual hosted parallel frontend/backend checks, approved scanner reports, SBOM/signatures, scoped OIDC and immutable ECR artifact; local mocks never count as security scan or hosted CI.",
cost="Local $0; CI minutes, scanner licences/registries, KMS signing requests and registry usage. Existing ECR reused.",
cleanup="Keep release evidence and immutable digests, rotate or revoke temporary authorized access only via owner. No IAM deletes in runner.",
gates=["Actual scanner/SBOM/signature evidence","OIDC scope and actual STS positive/denial proof","Hosted PR/main/release pipeline success and controlled failure","Security gate/exception/rejection review"]),
5: dict(local="Render all three reusable base overlays using the same fictional immutable pair, validate schema and policies, then exercise signed fixture tamper rejection. Inspect workload placement, private API, readiness, HPA, PDB, service accounts and environment isolation.",
console="AWS EKS > dedicated sandbox cluster > Overview/Networking/Access/Add-ons/Resources. Confirm private workers, node-pull IAM, CNI/NetworkPolicy support, metrics API, CoreDNS and ownership tags. EC2 > target groups and ALB: inspect only if approved; no public ingress in unauthenticated baseline. Use proposed QA/PROD overlays for review, DEV-only approved manual sandbox exercise before Argo.",
cli='''# See LAB17 for dedicated fresh kubeconfig and scope checks:
python3 samsitconcepts-studio-analytics-infra/scripts/verify_eks_sandbox.py --profile "$AWS_PROFILE" --account "$SANDBOX_ACCOUNT" --cluster "$SANDBOX_CLUSTER" --context "$CTX"
kubectl --context "$CTX" get nodes
kubectl --context "$CTX" -n ui-dev get deploy,svc,pods,hpa
kubectl --context "$CTX" -n api-dev get deploy,svc,pods,hpa
# Preview using original guard (never apply preview):
(cd samsitconcepts-studio-analytics-gitops && bash security/check_overlays.sh)''',
positive="Three valid rendered environments; identical digests; only ClusterIP API; readiness/HPA policies and resource allocation verified.",
negative="Invalid public backend, wrong namespace, mutable image, missing policy or tampered signature must reject. Production and preview manifests must never be applied.",
accept="Kustomize schema and policy validation plus actual sandbox namespace, HPA/probe/network enforcement evidence; real EKS/edge validation requires ownership and secure authentication.",
cost="Local $0 AWS; EKS control-plane hours, node EC2/EBS, NAT/endpoints, ALB only when approved; share dedicated sandbox for subsequent modules. See module05 cost guide.",
cleanup="Retain dedicated cluster, namespaces and verified artifacts for Project 06. Do not delete shared VPC/cluster/ALB or modify existing production resources.",
gates=["Approved immutable pair across environments","Scoped EKS workload/service deployment proof","Private routing and allowed/denied network tests","Probe/HPA/PDB/rolling update evidence","Reviewed base and environment overlay differences"]),
6: dict(local="Create disposable local signed CMP fixture; include verified release and operator policy, observe desired/live drift fixture, hook sequence and promotion decision. Do not apply generated manifests. Continue on same EKS sandbox after approved prerequisites.",
console="EKS > cluster > workloads verify dedicated Argo installation and controller role; review repo-server sidecar, evidence volume and scopes. Argo UI > Settings > Repositories (read-only GitOps), Projects (exact source/destinations), Applications > Details, resource tree, sync/health/history. No CI Kubernetes access; secure login and TLS.",
cli='''# Explicit read-only scope before operator work:
python3 samsitconcepts-studio-analytics-infra/scripts/verify_argocd_scope.py --profile "$AWS_PROFILE" --account "$SANDBOX_ACCOUNT" --cluster "$SANDBOX_CLUSTER" --context "$CTX" --environments dev
kubectl --context "$CTX" -n argocd get pods,svc
argocd app get studio-analytics-dev --hard-refresh
argocd app diff studio-analytics-dev
argocd app history studio-analytics-dev
# Follow reviewed module06/OPERATOR-RUNBOOK.md to build trusted CMP, store evidence and approve sync.''',
positive="Signed digest evidence rendered by trusted CMP; source/destination allowlist; drift comparison and ordered hooks validated.",
negative="Null lock, wrong account/app/config, tampering, unapproved QA/PROD and revision override denied; wrong hook fails.",
accept="Actual approved Argo config and observed health/sync/history/rollback evidence after protected GitOps PR; only local fixture completed automatically.",
cost="Argo controller/repo-server/node capacity, CMP registry/storage, evidence PVC; existing EKS/ECR reused; see module06 cost guide.",
cleanup="Retain Argo and evidence; cleanup only approved dedicated instance after final project. Do not delete unrelated Applications/AppProjects or shared PVC.",
gates=["Actual Argo components/RBAC/CMP/repo connection","Observed reconciliation/drift and safeguards","Real promotion evidence and independent approval as applicable","Sync waves and migration hook failure/health assessment"]),
7: dict(local="Review workload identity and exact role/service account, runtime configuration, token callback and network security. Test mocked identity, secrets access, DB IAM token and signed OIDC assertion handling; validate secure DEV fictional manifest. Secure profile remains disabled until real approval.",
console="EKS > Add-ons verify Pod Identity agent; Access > associations scope backend only. IAM > role trust/policy. Secrets Manager > metadata/version/rotation, SSM > approved path only, never reveal values. RDS > Aurora IAM and TLS; EC2 > security groups/private routing; ALB HTTPS listener, ACM, WAF and Google OAuth app exact callback; verify auth and denial.",
cli='''aws sts get-caller-identity --profile "$AWS_PROFILE"
aws eks list-pod-identity-associations --cluster-name "$SANDBOX_CLUSTER" --region us-east-1 --profile "$AWS_PROFILE"
kubectl --context "$CTX" -n api-dev get sa,deploy,networkpolicy
# Run module07/OPERATOR-RUNBOOK.md for reviewed Terraform, scoped config, verified CMP and real secure DEV tests.
# Do not print token, secret, environment dump, database password or ID token.''',
positive="No static credentials, scoped role/provider, fresh DB token/TLS checks, accepted valid auth claims and reviewed private network.",
negative="Wrong account/role/URI, unauthorized resource, invalid signature/audience, expired token, missing config and public backend rejected.",
accept="Real DEV workload identity, secrets/config, IAM DB access and secure Google/ALB/WAF auth validated; QA/PROD security still separately designed and approved.",
cost="IAM associations generally not direct resource charge; Secrets Manager, KMS, SSM advanced parameters, Aurora/ALB/WAF and network usage incur costs; module07 cost guide.",
cleanup="Retain approved DEV identity/config for Project 08. Rotate/revoke only owned secrets or role after dependent workloads stop; never delete shared keys/roles.",
gates=["Actual scoped Pod Identity and forbidden access check","Authorized secrets/config retrieval and denied unrelated access","Actual Aurora TLS/IAM DB login and denial","Secure SSO/session, TLS/WAF/private backend proof"]),
8: dict(local="Run forward-only migration and integration tests, including local SQLite and mocked SDK/HTTP. Optional --postgres uses approved non-root PostgreSQL binaries for actual isolated DB tests. Validate fictional migration profile. Prepare externally approved synthetic data and bounded operator-only paid probes.",
console="RDS > database config/IAM/backups/PITR; verify migration role and job. S3 > bucket versioning/encryption/prefix restrictions. Bedrock > approved model/quota. Databricks > SQL warehouse, Unity Catalog Gold/Silver training schema grants, AI Gateway/serving and separate OAuth principals. Verify synthetic outputs; no customer data.",
cli='''# Optional actual isolated PostgreSQL gate:
./run-module.sh 08 --postgres
# Approved read-only AWS scope and migration/integration inspection:
aws rds describe-db-clusters --region us-east-1 --profile "$AWS_PROFILE"
kubectl --context "$CTX" -n api-dev get jobs,pods
# Use module08/OPERATOR-RUNBOOK.md for signed release, DBA-reviewed PreSync,
# bounded S3/Bedrock and Databricks SQL/AI probes. No unattended paid calls.''',
positive="Additive migrations succeed, incompatible downgrade denied; scoped data access and synthetic service response contracts pass.",
negative="Migration lock/failed revision, wrong role/CA, blocked S3 prefix/model, throttling and invalid Databricks auth/query/inference fail safely; no automatic provider failover.",
accept="Actual PG CI, DBA approved backup/migration and compatible reader, real AWS and Databricks integration tests/denials; simulation not production proof.",
cost="Aurora capacity/storage/I/O, S3 requests/GB, Bedrock token use, Databricks DBU/serverless usage and separate grants; quotas cap paid probes; see module08 cost guide.",
cleanup="Retain schema/app release for Project 09. Do not drop DB or auto-downgrade. DBA approves synthetic-data and test resource cleanup; no shared warehouse termination.",
gates=["Actual isolated PostgreSQL CI and approved Aurora PreSync evidence","Actual bounded S3/Bedrock positive/negative probes","Approved synthetic Databricks SQL/Gold/Silver queries and grants","Actual AI Gateway auth/inference/negative and usage evidence"]),
9: dict(local="Reuse locked artifact, run backend/frontend/loopback and signed assurance fixtures, validate 25-case test matrix and rollback policy. Prepare but do not invent production approval. Isolated secure DEV and QA/PROD design must be authorized before actual promotion.",
console="Bitbucket > PR/release run review exact commit/digests and tests. ECR > image digest/scan/sign evidence. Argo UI > Application > revision/health/sync/history; EKS > deployment rollout/readiness; ALB > targets; CloudWatch > scoped metrics/latency/errors. RDS > backups/PITR review with DBA. Review production-simulation change window and separate approvers.",
cli='''argocd app get studio-analytics-dev --hard-refresh
kubectl --context "$CTX" -n ui-dev rollout status deployment/studio-analytics-ui --timeout=120s
kubectl --context "$CTX" -n api-dev get deploy,pods
# Use actual deployment names from manifests, not an assumed production name.
# Maintain exact revision/evidence; module09/OPERATOR-RUNBOOK.md and RECOVERY-RUNBOOK.md
# define protected full-sync and approved Git revert. Never directly roll back a DB.''',
positive="Correct image pair/revision, independent signed assurance and approved window; local host outage/recovery and evidence validation; complete 25 case matrix reviewed.",
negative="Wrong release hash, old evidence, unapproved window, migration incompatibility or failed smoke blocks promotion; existing data not restored by Git revert.",
accept="Real authorized QA/production-simulation evidence (all relevant gates), approval roles, controlled deployment and compatible recovery proof. No simulated score presented as production status.",
cost="Retain prior signed images and evidence; CI minutes, target capacity during rolling surge, metrics, controlled backup/restore cost; see module09 cost guide.",
cleanup="Retain rollback candidates and approved recovery records. No direct kubectl rollback, unsafe DB downgrade, or artifact deletion before retention review.",
gates=["All applicable actual 25-case validation evidence","Distinct approval/signature/release window and reviewed protected PR","Actual controlled sync/rollout/smoke and health evidence","Actual approved rollback or recovery exercise and compatibility review"]),
10: dict(local="Build frontend and run cumulative suite/real loopback telemetry; execute 40 tabletop scenarios and 170-row backlog generation without touching actual Jira, calculate KPI on empty input as unknown, validate protected infrastructure workflow. Review all prior external gaps and draft handover.",
console="CloudWatch > log groups, dashboards, alarms; SNS > encrypted topic and confirmed subscription; EKS Container Insights only when owner approves; ECR/Argo/ALB/Aurora/NAT/S3/Bedrock and Databricks native evidence review. Jira > sandbox project import after review (real defects only); review board/sprints/kpis. Terraform state bucket/key, lock and ownership in S3/IAM (approved account).",
cli='''aws sts get-caller-identity --profile "$AWS_PROFILE"
aws cloudwatch describe-alarms --profile "$AWS_PROFILE" --region us-east-1
# Existing dedicated observability root; fmt only before authorized init/plan:
(cd samsitconcepts-studio-analytics-infra/environments/observability && terraform fmt -check)
python3 scripts/incident_drill.py F40
# Follow module10/INFRASTRUCTURE-CICD.md for protected reviewed plan and apply.
# Never apply using an unrelated state root; do not recreate shared infrastructure.''',
positive="Actual loopback matching correlation IDs, telemetry sanitization, policy and plan fixture accepted; 40 potential incidents and backlog/KPI formulas reproducible.",
negative="Wrong digest, deleted/replaced/unapproved Terraform resource, missing metrics, unvalidated recovery or duplicate KPI event must block or remain unknown.",
accept="Real collector/alert receipt, approved state+plan/apply/cleanup and all owner signoff; actual Jira/delivery metrics only after measurement. Local tabletop not incident closure.",
cost="Custom EMF metrics, logs ingestion/query/storage, dashboards, alarms, SNS, KMS, state and OTel/Container Insights separately; see existing illustrative estimate, recheck pricing. Local $0 AWS.",
cleanup="After sign-off, follow per-module reverse dependency cleanup. Verify actual billing/retention and owner approval. Never automatically destroy cloud resources or delete state, ECR digests or backups.",
gates=["Actual sandbox monitoring, log/digest correlation and alert notification; optional trace validation","Approved incident drill and measured recovery","Reviewed Jira board and actual KPI data, not invented progress","Actual state/plan/apply protection, cleanup and stakeholder sign-off"])
}
