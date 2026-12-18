# LAB 11 — ECR infrastructure, artifact publication and recovery runbook
## Boundaries / approvals
Use dedicated AWS sandbox, us-east-1, named short-lived SSO profile and approved budget. No production/shared account. Terraform provisions exactly 2 private repositories, 2 lifecycle policies, 2 scoped customer-managed IAM policies; no IAM user, permanent AWS key, role attachment, EKS, NAT, VPC, ALB, KMS key or account-wide registry changes. Verify prefix ownership and existing repo/POLICY names first. Existing repos or policies: stop and validate ownership/import plan with platform owner; never delete or silently adopt. Terraform state in environments/artifacts is only for single-user lab; keep local state/plan private, backend locking and approved centralized state LAB40. Do not share state or plan. Use terraform >=1.12.2, provider 6.14.0, AWS CLI v2, Docker Engine + Compose v2, Python 3.12. Actual provider schema/plan still needs workstation validation; authoring restricted provider plugin socket.

## 1. Account identity and read-only discovery (CLI)
    aws configure sso --profile studio-lab-sso
    aws sso login --profile studio-lab-sso
    export AWS_PROFILE=studio-lab-sso
    export AWS_REGION=us-east-1
    aws sts get-caller-identity --profile "$AWS_PROFILE" --region "$AWS_REGION"
    aws ecr describe-repositories --profile "$AWS_PROFILE" --region "$AWS_REGION"
    aws ecr get-registry-scanning-configuration --profile "$AWS_PROFILE" --region "$AWS_REGION"
    aws iam list-policies --scope Local --profile "$AWS_PROFILE"
Confirm actual account equals independently approved sandbox account. Do not paste IDs/ARNs to public channels. Confirm no existing prefix conflict (studio-analytics-lab default); choose dedicated unique suffix, use exact names throughout. If repo read permission restricted, ask admin. No automatic registry-scan configuration change.
 
## 2. Infrastructure CLI deployment
From infrastructure repository:
    cd environments/artifacts
    cp terraform.tfvars.example terraform.tfvars
Edit locally: replace placeholder account with approved account, named profile, owner, dedicated prefix, AES256 default (or existing approved KMS key ARN with permissions; encryption choice validated before creation). Do not change existing repository encryption through replacement.
    terraform init
    terraform fmt -check -recursive
    terraform validate
    terraform test
Mock tests do not contact AWS. Separately run module tests:
    (cd ../../modules/ecr && terraform init -backend=false && terraform validate && terraform test)
Review actual plan:
    terraform plan -out=artifact.tfplan
    terraform show artifact.tfplan
Only six resources expected from new state; no destruction/replacement, no shared changes. If diff is unexpected stop. Plan file and state can include sensitive metadata; review privately. After approved change record:
    terraform apply artifact.tfplan
    terraform output repository_names
    terraform output repository_urls
    terraform output publisher_policy_arn
    terraform output puller_policy_arn
Terraform allowed_account_ids rejects mismatches and region is fixed. Terraform cannot determine business ownership; approval is manual. State locally locked; no concurrent apply or state deletion.

## 3. AWS Console verification
AWS Console → select approved account and us-east-1 → Elastic Container Registry → Private registry → Repositories → select the two exact names. Verify tag immutability IMMUTABLE (no exclusions), encryption AES-256 or approved KMS key, scan on push, Project/Environment/Owner tags. Lifecycle policy: review untagged images older than 14 days only. Release tags are never automatically expired by this policy. Never untag a deployed or rollback image. Console lifecycle preview may be used; wait for result; confirm no tagged release selected. Terraform remains source of truth; avoid manual drift.
IAM → Policies → search two exact managed policy names; inspect JSON. Platform/security admin attaches publisher to a named dedicated sandbox SSO permission set/role per org process, and puller to approved execution role when EKS exists. No automatic attachment. Publisher can push only two repos and read scan findings; no image deletion, repo configuration or IAM changes. ECR authorization/registry scan read require resource "*"; repo-level actions restricted by ARN. Puller can only authenticate and pull from two repos, not upload. AWS EKS node role or Fargate pod execution role pulls images, NOT Pod Identity (runtime AWS service permissions).
Registry → Scanning: BASIC and approved SCAN_ON_PUSH filter covering both repo names. Registry settings may override repository flag, so confirm actual scan filter. If Enhanced/Inspector is already enabled, do not downgrade it: use organization-approved enhanced findings policy or postpone this BASIC lab. Only sandbox owner may adjust existing filters with change approval (add exact repo filters without replacing other rules). If the filter is missing, publisher fails closed. Basic scans OS packages, not application dependency coverage; LAB12/15 add fuller scans. Inspect each image digest and findings, not deprecated DescribeImages scan status.
 
## 4. Release prerequisites and dry run
From application repository, follow LAB06/07: approved protected-main commit; bump VERSION through PR if necessary; fetch origin/main; checkout exact approved main commit; annotate version tag (e.g. v0.1.1 for new lab). Use actual Jira/PR and unique numeric build ID. Never overwrite tag; verify no release is already published. Ensure clean Git tree. Record exact base manifests from trusted source:
    docker buildx imagetools inspect node:22-bookworm-slim
    docker buildx imagetools inspect python:3.12-slim-bookworm
Inspect published linux/amd64 variants and approve digest/provenance; use top-level index digest or amd64 manifest digest with pinned tag. Never copy fictional digests as actual. Set shell variables NODE_BASE and PYTHON_BASE to actual tag@sha256 references, ACCOUNT to independently approved sandbox ID, PREFIX to Terraform prefix, SOURCE_REPO to actual workspace/repo, PR and BUILD to approved numeric IDs; TAG and ISSUE refer to real approval.
    python3 scripts/publish_release.py --tag "$TAG" --issue "$ISSUE" --pr "$PR" --build "$BUILD" --source-repository "$SOURCE_REPO" --account "$ACCOUNT" --profile studio-lab-sso --prefix "$PREFIX" --node-base "$NODE_BASE" --python-base "$PYTHON_BASE" --output ../evidence-lab11
Default is plan only; no Docker or AWS command is executed, but Git source validation runs. Use fresh external output directory. Local Docker daemon only; remote contexts prohibited. Review plan and permissions. On approved sandbox execution add:
    --execute --confirm-sandbox "$ACCOUNT"
(append to full previous command, not as a standalone command).
 
Publication archives tracked frontend/backend/compose from the approved Git SHA, builds independent linux/amd64 images with release labels, starts disposable Compose against exact built tags, checks non-root/read-only/private API/health/outage/recovery, then authenticates to ECR using password-stdin, temporary local Docker auth configuration. The script pushes both immutable version tags, compares docker push digest with ECR DescribeImages, polls DescribeImageScanFindings by digest, rejects incomplete/unsupported/timeout or HIGH/CRITICAL OS findings. It does not sign, deploy, update GitOps or approve release. Some images may already exist after a failure; metadata is only written after both scans pass. Do not automatically delete/replace them. Investigate and use a new approved version after remediation (or follow separately reviewed manual recovery using exact retained digest and provenance). Keep scan exceptions for LAB15 policy; no bypass here. Docker logging may include build paths; redact before sharing.

## 5. CLI evidence after successful publication
    for component in frontend backend; do
      aws ecr describe-images --repository-name "$PREFIX-$component" --image-ids imageTag="$TAG" --profile studio-lab-sso --region us-east-1 --query 'imageDetails[].{digest:imageDigest,tags:imageTags,size:imageSizeInBytes,pushed:imagePushedAt}'
      aws ecr get-lifecycle-policy --repository-name "$PREFIX-$component" --profile studio-lab-sso --region us-east-1
    done
Use actual digest from release.json (not local image ID, not inferred), verify with:
    aws ecr describe-image-scan-findings --repository-name "$PREFIX-frontend" --image-id "imageDigest=$FRONTEND_DIGEST" --profile studio-lab-sso --region us-east-1
Repeat for backend. To verify approved pull role, use separate named approved short-lived profile and docker login password-stdin with isolated Docker config. On a local Unix Docker daemon only, after validating the pull role's account, set REGISTRY to actual approved registry and PULL_PROFILE to approved role. Use your local socket endpoint from docker context inspect (for Desktop use the actual Unix endpoint, not a guessed path):
    AUTH_DIR=$(mktemp -d)
    chmod 700 "$AUTH_DIR"
    printf '{"auths":{"%s":{}}}\n' "$REGISTRY" > "$AUTH_DIR/config.json"
    (set -o pipefail; aws ecr get-login-password --profile "$PULL_PROFILE" --region us-east-1 | DOCKER_CONFIG="$AUTH_DIR" DOCKER_HOST="$LOCAL_DOCKER_HOST" DOCKER_CONTEXT= docker login --username AWS --password-stdin "$REGISTRY")
    DOCKER_CONFIG="$AUTH_DIR" DOCKER_HOST="$LOCAL_DOCKER_HOST" DOCKER_CONTEXT= docker pull "$REGISTRY/$PREFIX-frontend@$FRONTEND_DIGEST"
    DOCKER_CONFIG="$AUTH_DIR" DOCKER_HOST="$LOCAL_DOCKER_HOST" DOCKER_CONTEXT= docker pull "$REGISTRY/$PREFIX-backend@$BACKEND_DIGEST"
    rm -f "$AUTH_DIR/config.json"; rmdir "$AUTH_DIR"
If login/pull fails, remove only temporary auth directory/config, correct identity or context; do not reuse other credentials. If credential helper is used by your workstation, follow organization credential isolation procedure instead. Pull by full repository URI@digest. Do not echo token, use --debug, or store credentials in Git. Immutable tag cannot be reused for a differing manifest. Negative check: using a non-release disposable tag on these owned sandbox repos, push one locally tested image, then attempt a different manifest at same tag; expect ImageTagAlreadyExistsException. Never test on a release or shared repo. Read-only pull role should deny PutImage and upload actions; use IAM policy simulator for the specific authorized role or an approved disposable tag test, never alter production. Retain receipts for approved denial. Preview lifecycle only when administrator approves the exact sandbox repo; no deletions are made by preview:
    aws ecr start-lifecycle-policy-preview --repository-name "$PREFIX-frontend" --profile studio-lab-sso --region us-east-1
    aws ecr get-lifecycle-policy-preview --repository-name "$PREFIX-frontend" --profile studio-lab-sso --region us-east-1
Wait for COMPLETE and review every selected digest; only eligible untagged expiry candidates. Repeat for backend. The publisher policy does not grant StartLifecyclePolicyPreview; use approved admin/read-review process. No actual test results claimed until run.

## 6. Module 02 integration
Only if both real digests and scans validated and independently approved: the release.json schema is unchanged (artifact_mode registry-reference). From GitOps repo, branch from current approved main, e.g. promotion/SIA-11-dev-artifact, run:
    python3 scripts/gitops_release.py promote --env dev --release ../evidence-lab11/release.json --evidence "EVIDENCE:approved-release-ticket"
Follow LAB08 for git add, Jira-keyed commit, PR/content checks and independent review; QA and PROD simulation copy exact record, do not rebuild. Module 02 release contract cannot verify registry by itself; reviewer must check scan/approval/digest evidence. Do not use fictional simulation artifacts for deployment. Argo CD/Kustomize not deployable yet; locks represent desired-state records only. No direct EKS deployment.
 
## 7. Cleanup, only your isolated sandbox
Stop/remove only lab Compose project (docker compose down; smoke project cleans itself); optional docker image rm exact local lab tags, never prune shared Docker indiscriminately. Docker token expires; isolated config removed after publisher exits. For AWS, verify no consumers, all current/rollback release refs and retention/approval sign-off; retain release and audit evidence. Detach two policies only from approved training roles/permission sets (admin), do not detach shared policies. Inspect repo names, images and tags; remove only explicitly approved disposable digest(s) from the dedicated training repositories via console Images → select exact digest → Delete or:
    aws ecr batch-delete-image --repository-name "$PREFIX-frontend" --image-ids imageDigest="$APPROVED_DISPOSABLE_DIGEST" --profile studio-lab-sso --region us-east-1
Never execute with live release or rollback digest. Repeat for exact approved backend digest. The publisher policy deliberately cannot delete. If retained images still needed, keep repositories and pay storage; force_delete false protects nonempty repos. Empty both only after approval. Then:
    terraform plan -destroy -out=cleanup.tfplan
    terraform show cleanup.tfplan
    terraform apply cleanup.tfplan
Review exact six owned resource changes and no unexpected deletes. Verify ECR names no longer exist, policy detach/deletion, budget/billing. Remove local plan/state only after destruction proof and according to evidence policy, not while live resources remain. Registry scanning filters manually added by owner require separate approved cleanup; no automatic broad changes.

## Official references
- https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html
- https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html
- https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html
- https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning-filters.html
- https://docs.aws.amazon.com/AmazonECR/latest/userguide/lifecycle_policy_examples.html
- https://docs.aws.amazon.com/service-authorization/latest/reference/list_ecr.html
- https://registry.terraform.io/providers/hashicorp/aws/6.14.0/docs/resources/ecr_repository
- https://aws.amazon.com/ecr/pricing/
