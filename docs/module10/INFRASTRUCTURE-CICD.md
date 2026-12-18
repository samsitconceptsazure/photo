# Infrastructure change-control pipeline (LAB40)
![Infrastructure and application delivery](../diagrams/module10-delivery.png)

Two separate paths: app Bitbucket CI tests/build/sign/publish immutable ECR pair → GitOps PR → Argo CD full sync to EKS; infrastructure repository PR format/validate/security/plan review → independently authorized Terraform operator applies saved plan → verification. CI must not directly deploy to EKS. Existing customer VPC, EKS, ALB, ACM, WAF, Aurora and IAM are not imported, recreated or altered without explicit ownership validation. M03 ECR, M04 CI OIDC, M07 Pod Identity and M08 integration IaC are independent roots; LAB40 adds only dedicated monitoring root and guard. Existing roots retain their module-specific process; guard does NOT authorize other roots.

## Prerequisites / console
AWS sandbox only (approved account, cost and role); use AWS CLI SSO/short-lived credentials, Terraform 1.12.2+ and verified AWS provider 6.14.0. Cloud owner inventories via read-only discovery script; record resource owner and existing state (no blind import). Create or reuse an independently approved dedicated state backend outside this root: S3 console → bucket Properties → versioning enabled, encryption with approved CMK, block all public access, mandatory TLS and retention. Separate state admin and scoped writer; state and plan may contain sensitive material. State role authorized only to list exact prefix, get/put exact state, get/put/delete .tflock object, and KMS permissions restricted to key; state file itself not delete permission by default. Never share state across environments or disable locking. Backup/version recovery needs separate owner review. Do not migrate existing state without approved ownership, private backup and controlled window. Provider allowed_account_ids checked at execution. Confirm approved KMS service key policies for monitoring SNS and CloudWatch Logs.

## Step 1 — PR validation (no AWS access)
Use existing infrastructure Bitbucket pipeline (self-hosted isolated scanner runner). Added custom validation step invokes terraform fmt/init -backend=false/validate, and unit tests. Tool download source and checksums must be approved; scanners use existing security/check.sh (organizational approvals). No AWS credentials or state in PR; no apply. In Bitbucket Settings → Pipelines → Runners, approve self-hosted runner labels and read-only toolchain; enable protected main and review checks. Confirm no credentials inherited. Plan/apply is an independently approved operator workflow outside hosted CI, not automatic.

## Step 2 — protected plan
Use reviewed clean checkout of infrastructure main. Store backend.hcl, tfvars and plans outside Git, in approved private storage with restrictive permissions. Fill only approved references from example; set unique prefix; never use placeholders in live account. Confirm same AWS sandbox account in STS and tfvars; independently verify role, region, state key, locking and cost.
```bash
cd samsitconcepts-studio-analytics-infra/environments/observability
umask 077
export AWS_PROFILE='<approved-short-lived-profile>'
aws sts get-caller-identity
terraform fmt -check
terraform init -backend-config="$PRIVATE/backend.hcl" -input=false
terraform validate
terraform plan -lock-timeout=60s -input=false -var-file="$PRIVATE/observability.tfvars" -out="$PRIVATE/observability.tfplan"
chmod 600 "$PRIVATE/observability.tfplan"
COMMIT=$(git rev-parse HEAD)
python3 ../../scripts/plan_guard.py "$PRIVATE/observability.tfplan" --prefix "$PREFIX" --commit "$COMMIT" > "$PRIVATE/plan-review.json"
```
Plan and JSON can include secrets. Review actual plan privately; do not publish raw JSON/binary as CI artifact. Guard is additive or update only for exact monitoring resources, pinned provider and prefix; blocks delete, replacement, import, drift, deferred/incomplete plans, unknown resources and dirty Git. Necessary but not sufficient: inspect all parameters, IAM/key, state and cost impact; guard cannot certify policy or current remote state. Failed guard means stop. Redacted output shows actions/hash/commit, not approval. Drift detected: investigate owner; no auto-remediation.
Reviewer approves exact account, state key, commit, SHA-256, prefix, change list, window, risk, cost, rollback/cleanup and independent operator in change ticket. Separate plan creator, reviewer, apply identity. Verify independently recorded digest.

## Step 3 — operator apply (external; not run)
In approved window, re-auth to scoped apply role, check STS, region, exact clean commit and state backend; verify approved checksum, review saved plan privately and confirm unchanged state/expiry. If stale or changed, discard and request new approval. Terraform obtains lock and rejects stale plans; do not override.
```bash
python3 ../../scripts/plan_guard.py "$PRIVATE/observability.tfplan" --prefix "$PREFIX" --commit "$APPROVED_COMMIT" --expected-sha256 "$APPROVED_PLAN_SHA256"
# Only after independent approval and successful preceding verification.
terraform apply -lock-timeout=60s -input=false "$PRIVATE/observability.tfplan"
terraform output
terraform plan -lock-timeout=60s -input=false -var-file="$PRIVATE/observability.tfvars" -detailed-exitcode
```
Applying saved plan is noninteractive: the external change ticket is approval. Exit 0 means no diff, 2 means change (review; no apply), 1 error. CloudWatch/SNS console verify names/tags, encryption, retention, metrics and notification. Save only redacted evidence and reviewed plan hash. Cleanup separately approved: disconnect collector, unsubscribe authorized destinations, archive evidence, inspect destroy plan for only dedicated M10 resources, apply reviewed destroy with dedicated role, verify removed. Guard intentionally blocks normal destroy. Do not delete existing state bucket/key, cluster or shared resources; retain state versions/evidence per policy, review billing.

## Official references
- https://developer.hashicorp.com/terraform/language/backend/s3 — native lockfile, IAM.
- https://developer.hashicorp.com/terraform/cli/commands/show — sensitive plans.
- https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Embedded_Metric_Format.html — EMF.
- https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/ContainerInsights.html — Container Insights.
- https://support.atlassian.com/jira-cloud-administration/docs/import-data-from-a-csv-file/ — CSV importer.
- https://dora.dev/guides/dora-metrics-four-keys/ — metrics.
