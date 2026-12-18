# LAB 13 — Passwordless Bitbucket AWS OIDC authentication
**Module 04 / INF-13 / EP-04 / US-013 / TASK-013**

## Identity flow and controls
Bitbucket deployment step obtains OIDC JWT; AWS IAM OIDC provider validates issuer/audience and STS verifies token signature/expiry/trust; role assumes temporary session scoped to two ECR repositories and specific KMS signing key. Bitbucket repository and deployment UUIDs must match exact subject. The standard subject has braces around repo, deployment and step UUID; wildcard only on ephemeral step UUID in AWS trust. Audience is `ari:cloud:bitbucket::workspace/<workspace UUID without braces>`. The local JWT decode is only a preflight sanity check, not cryptographic trust. AWS IAM cannot enforce Bitbucket custom branch claims; protect main and restrict deployment environments in Bitbucket. Never use Google OIDC (user SSO), Pod Identity (workload) or node/EKS image pull credentials for CI. There is no Kubernetes or infrastructure apply access.

## Console setup
1. Bitbucket app repository > Repository settings > Pipelines > OpenID Connect. Copy issuer and audience plus workspace/repository identifiers. In Deployments configure dedicated `sandbox-release` restricted to main and authorized maintainers; record environment UUID. Features/permission restrictions may require a plan/license; if unavailable do NOT enable cloud release.
2. AWS IAM sandbox > Identity providers: search for exact issuer; reuse if owned and configured audience, otherwise approve creation. Do not modify another team's provider. Role > Trust relationships: verify Federated provider, sts:AssumeRoleWithWebIdentity, StringEquals aud and StringLike sub restricted to known repo and environment. Inspect permissions: LAB11 publisher policy (read and publish only), exact KMS key and ECR layer read; no broad AWS access.
3. KMS > key policy: confirm key permits role through approved IAM delegation. No static keys. Review CloudTrail STS activity after authorized release; store sanitized event IDs without JWT.
4. Bitbucket Deployments > sandbox-release variables: CI_ACCOUNT, CI_PREFIX, CI_WORKSPACE, CI_WORKSPACE_UUID (braces), CI_REPO_UUID, CI_DEPLOYMENT_UUID, CI_ROLE_ARN, CI_SIGNING_KEY_ARN, CI_PUBLIC_KEY_SHA256, NODE_BASE, PYTHON_BASE. Confirm UUIDs with issuer/audience UI. Token comes from oidc:true, do not configure AWS_ACCESS_KEY_ID or AWS_SECRET_ACCESS_KEY. Store approval variables in deployment scope and restrict edit rights.

## Terraform workflow (CLI)
First create approved LAB11 ECR resources and publisher policy. Verify named sandbox profile and key. In infra repo:
```bash
cd environments/ci-identity
cp terraform.tfvars.example terraform.tfvars
# edit approved sandbox account, profile, IDs, KMS ARN and ownership decision.
aws sts get-caller-identity --profile studio-analytics-sandbox
terraform init
terraform fmt -check
terraform validate
terraform plan -out=ci-identity.tfplan
terraform show ci-identity.tfplan
# Authorized reviewer checks changes: only OIDC provider (unless reuse), CI role and two attachments/policies.
# Explicit approval required.
terraform apply ci-identity.tfplan
terraform output role_arn
terraform output -raw issuer
terraform output -raw audience
terraform output -raw trust_policy
```
Use local state only for isolated single-person sandbox; lock/dedicated encrypted state required in team environment (LAB40). Never commit tfvars/state/plan. If provider is shared, set reuse_existing_provider=true and validate existing audience; no automatic import or delete. No default AWS profile. Confirm publisher policy from LAB11 has expected permissions; role trust references the exact account/prefix policy. KMS key preexists; not provisioned by this module.
`ci_release.py` writes token to chmod-600 temporary file, uses named profile backed by web identity, removes inherited AWS credential variables and overrides endpoints, verifies caller account and assumed-role ARN, cleans temporary files. AWS CLI and Cosign SDK independently use temp credentials. No token printed.

## Tests
- Synthetic claim tests: expected issuer/aud/sub/time accepted by local sanity check only. Wrong repo, deployment, issuer, audience, expired or missing env subject, future time, malformed token block. Test removes inherited static environment variables. Unit tests do not prove actual trust.
- Positive live: run LAB14 custom release on main in sandbox-release; review CloudTrail AssumeRoleWithWebIdentity and exact role identity; CI validates account before pushing.
- Negative live: use dedicated separate disposable repo/other deployment environment with authorization to attempt assume same role; expect STS AccessDenied; never copy JWT between users. Try unauthorized ECR repository read/write through sandbox role; expect AccessDenied (read-only IAM simulation where feasible, no other resource mutation). Expired token should be denied by STS. Do not deliberately access real production.
- Validate AWS IAM access analyzer and policy simulator with ownership; STS federation and explicit boundary/SCP effects depend on account policy.

## Acceptance & DoD
Issuer, audience, repo/environment trust restrictions reviewed, short-lived role validated, unauthorized repo denied, deployment main restrictions and no static credential vars confirmed. Attach evidence of Terraform reviewed plan, AWS role outputs (redacted), actual pipeline and CloudTrail proof. Local formatting/init and claim tests do not complete live DoD.
Cleanup: disable release step and revoke runner/deployment access first; use reviewed Terraform destroy plan only for dedicated CI role and provider managed solely by this lab. Do not destroy reused provider, signing key or ECR. Check retained evidence/access reviews.
