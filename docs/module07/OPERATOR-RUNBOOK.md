# Sandbox operator runbook

## 0 — stop conditions
Use only a separate training AWS account, verified owner and budget. Do not use employer credentials, actual Studio Intelligence infrastructure, customer data or live production. Confirm EKS Linux EC2 nodes (Pod Identity not available on Fargate), supported EKS version and CNI NetworkPolicy behavior, private nodes, outbound reachability, dedicated Aurora PostgreSQL cluster (IAM auth enabled), the disposable database and existing dedicated ALB with approved domain/Google OIDC. Obtain authorization from platform, security, DBA and release roles. Do not create a public ALB just to test this module. Do not run Terraform apply until owner approves the exact plan; don't modify or import shared resources.

Use a verified AWS CLI v2 SSO profile, kubectl matching cluster, Argo CLI, Terraform >=1.12.2, pinned AWS provider 6.14.0, Python 3.12/Linux amd64 and Node 22 from earlier modules. Set shell variables using actual sandbox references, not placeholders. Use a new shell; disable shell tracing and commands that dump env or secrets.

    export AWS_PROFILE='<approved-training-sso-profile>'
    export AWS_REGION=us-east-1
    export CLUSTER='<studio-analytics-sandbox-cluster>'
    export CTX='<verified-sandbox-kube-context>'
    aws sso login --profile "$AWS_PROFILE"
    aws sts get-caller-identity --query '{Account:Account,Arn:Arn}' --output json
    aws eks describe-cluster --name "$CLUSTER" --query 'cluster.{arn:arn,status:status,tags:tags}'
    kubectl --context "$CTX" get namespaces
    aws eks describe-addon --cluster-name "$CLUSTER" --addon-name eks-pod-identity-agent
    kubectl --context "$CTX" -n kube-system get ds eks-pod-identity-agent

If agent missing, platform owner uses AWS Console EKS > cluster > Add-ons > Get more add-ons > EKS Pod Identity Agent; select compatible version. Ensure node identity has eks-auth:AssumeRoleForPodIdentity and service endpoint reachable. CLI alternative for approved training cluster: aws eks create-addon --cluster-name "$CLUSTER" --addon-name eks-pod-identity-agent --addon-version "$APPROVED_AGENT_VERSION". Do not overwrite an existing add-on. Verify rollout and EKS Auth network connectivity. Block node metadata fallback with node-level protections (IMDSv2, hop limit and network controls); verify CNI enforcement, including link-local treatment. Do not inspect mounted token value or credential endpoint.

## 1 — prepare secrets and parameter (LAB26)
Authorized configuration administrator: Secrets Manager > Store a new secret > Other type of secret > store JSON with allowed_subjects list containing the approved Google immutable subject, not email. Choose reviewed encryption key, name studio-analytics/<slug>/dev/authz. Record full ARN including suffix, not values. For this module no Google or Databricks secret is consumed by application. Google client secret is stored with approved edge admin; future Databricks credentials are separately scoped, not added to this allowlist secret.

Parameter Store > Create parameter > name /studio-analytics/<slug>/dev/runtime; SecureString; choose key. JSON shape:

    {"db_host":"<actual Aurora writer endpoint>","db_name":"<sandbox DB>","db_user":"studio_analytics_app","db_port":5432,"s3_bucket":null}

The optional bucket name may be an approved synthetic-data bucket reference only; no S3 permissions granted yet. Use protected temporary files outside repository; don't type secret material as command line values, disable history/tracing, chmod 600, remove per policy after use. CLI examples:

    aws secretsmanager create-secret --name "$SECRET_NAME" --secret-string file://"$AUTHZ_FILE" --query ARN --output text
    aws ssm put-parameter --name "$PARAMETER_NAME" --type SecureString --value file://"$CONFIG_FILE" --query Version
    aws secretsmanager describe-secret --secret-id "$SECRET_ARN" --query '{ARN:ARN,RotationEnabled:RotationEnabled}'
    aws ssm describe-parameters --parameter-filters "Key=Name,Option=Equals,Values=$PARAMETER_NAME" --query 'Parameters[].{Name:Name,Type:Type}'

For customer-managed keys, add --kms-key-id / --key-id respectively and ensure key policies authorize only the reviewed workload role via service and context; no wildcard KMS rights. Keep version and rotation evidence, not content. Refresh in-memory allowlist within 60 seconds on next authorized request; expired caches fail closed on fetch failure (no stale secret). Rotate Google client secret through edge-owned process; subject allowlist changes use approved put-secret-value, verify revoked subject denied after cache window. Don't log JWT or allowlist. CloudTrail secret retrieval events may contain metadata; use restricted auditing.

## 2 — reviewed Terraform (LAB25)
In infrastructure repo, environments/workload-identity, copy terraform.tfvars.example to ignored terraform.tfvars and enter exact reviewed references. Obtain Aurora DbClusterResourceId (NOT identifier or endpoint) and IAM auth:

    aws rds describe-db-clusters --db-cluster-identifier "$DB_CLUSTER" --query 'DBClusters[0].{Endpoint:Endpoint,ResourceId:DbClusterResourceId,IAM:IAMDatabaseAuthenticationEnabled,Encrypted:StorageEncrypted}'
    terraform init
    terraform fmt -check
    terraform validate
    terraform plan -out=m07.tfplan
    terraform show -no-color m07.tfplan

Review only three managed objects: standalone role, inline policy and API DEV association. No production VPC/EKS/ALB/Aurora reconstruction. State is local for a disposable single-user lab; use approved encrypted locked remote state for teamwork (LAB40). Never commit state, plan or tfvars. Verify existing associations and role ownership before apply. With approval apply saved plan: terraform apply m07.tfplan. Outputs contain identifiers, not creds. Console IAM > Roles > secret and parameter exact resources, trust principal pods.eks.amazonaws.com and both STS actions with request tags; EKS > cluster > Access > Pod Identity associations: api-dev/studio-analytics-api only. No UI role is necessary. No migration role, ECR pull or CI role rights. Explicitly confirm no role association for ui-dev or studio-analytics-hooks.

    aws eks list-pod-identity-associations --cluster-name "$CLUSTER" --namespace api-dev --service-account studio-analytics-api
    aws iam get-role --role-name "$ROLE_NAME" --query 'Role.AssumeRolePolicyDocument'
    aws iam get-role-policy --role-name "$ROLE_NAME" --policy-name m07-runtime-read --query PolicyDocument

After secure deployment, inspect env names only using kubectl exec in the API workload (operator permission required); no printing values:
    kubectl --context "$CTX" -n api-dev exec deploy/studio-analytics-api -- python -c 'import os; print({k:k in os.environ for k in ("AWS_CONTAINER_CREDENTIALS_FULL_URI","AWS_CONTAINER_AUTHORIZATION_TOKEN_FILE","AWS_EC2_METADATA_DISABLED")})'
    kubectl --context "$CTX" -n api-dev exec deploy/studio-analytics-api -- python -c 'from app.secure_runtime import Settings,pod_identity_session; s=Settings.from_env(); c=pod_identity_session(s).client("sts").get_caller_identity(); print({"account_matches":c["Account"]==s.account,"role_matches":c["Arn"].split("/")[1]==s.role_arn.split("/")[-1]})'

Run denied tests via authorized IAM policy simulation and dedicated non-sensitive test resources. Do not attempt to retrieve production secrets or actual credential tokens. Confirm UI has no Pod Identity env, no node creds and no authorized AWS traffic. Invalid identity -> fail closed. Pod injection applies on new pod creation, not existing pods.

## 3 — Aurora DB prerequisites and verification (LAB27)
DBA console RDS > Databases > dedicated Aurora cluster > Modify > IAM DB authentication (if not enabled, approval and maintenance review, do not alter shared cluster). Verify subnet groups private, no public DB instance, inbound PostgreSQL 5432 only from approved app pod/node security groups; actual enforcement tested. Encryption enabled at creation; no change to shared data. Backups enabled and retention reviewed.

Use approved DBA session with TLS verify-full, execute sql/bootstrap.sql from infra workload-identity against sandbox DB. No password for application role. Inspect pg_roles, pg_has_role('studio_analytics_app','rds_iam','member') and CONNECT, ensure role is not superuser/CREATEROLE/CREATEDB, and effective PUBLIC grants are checked. No general application CRUD/schema privileges yet. IAM auth token is valid 15 minutes for establishing a new connection; existing connection remains valid. Application pool max 3 per pod (HPA max 3 => up to 9), max lifetime 600s; each new physical connection signed immediately. Confirm connection counts and capacity. Do not copy token to clipboard, logging, kubectl args, manifest or Git.

Fetch AWS official RDS CA bundle from https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem using approved HTTPS retrieval, review provenance, record SHA-256; create reviewed platform-owned ConfigMap in api-dev BEFORE Argo sync:

    sha256sum "$CA_FILE"
    kubectl --context "$CTX" -n api-dev create configmap studio-rds-ca --from-file=global-bundle.pem="$CA_FILE" --dry-run=client -o yaml > "$REVIEWED_CA_MANIFEST"
    kubectl --context "$CTX" -n api-dev apply -f "$REVIEWED_CA_MANIFEST"

CA cert is public, not a secret. Change CA via reviewed config fingerprint and trusted rebuild; do not replace out-of-band. No plaintext database credentials. App readiness invokes SELECT 1,current_user over IAM TLS. Verify authorized connection with redacted diagnostic; no DSN or token output:

    kubectl --context "$CTX" -n api-dev exec deploy/studio-analytics-api -- python -c 'from app.secure_runtime import Runtime,Settings; r=Runtime(Settings.from_env()); print({"ready":r.readiness()}); r.close()'

DBA validate ssl via pg_stat_ssl and active application sessions, no auth token in logs. Use IAM simulation for unauthorized DB resource/user, and isolated live negative with an intentionally ungranted sandbox role; fake CA/hash in local tests. No data mutation. Don't disable TLS or broaden IAM to troubleshoot. A database outage should make readiness fail but liveness remain healthy; restore dependency and verify.

## 4 — protected edge and GitOps (LAB28)
ALB owner: existing sandbox ALB only. Route 53 record resolves to ALB; ACM correct TLS certificate, WAF attached to ALB, security groups permit approved clients only. Listener HTTPS 443 ordered authenticate-oidc then forward to Next.js target group only. Google Cloud project > OAuth web app client configured for exact callback https://<approved-sandbox-host>/oauth2/idpresponse. Google discovery issuer https://accounts.google.com; endpoints per approved IdP discovery, scope openid, secure cookie and short timeout as approved. Set OnUnauthenticatedRequest=authenticate, not allow; use distinct session cookie name. Never dump Google secret or put it in Git/Terraform state. No backend listener, target group or Ingress. ALB authenticates browser, signature verified independently in API against exact expected signer, issuer, client, expiration, fixed AWS key endpoint and sub allowlist. Next.js server forwards only signed claim header; never accepts unsigned x-amzn-oidc-identity, Google access token or cookie as backend identity. No write operations or public data.

Existing lab service is HTTP inside the private cluster. End-to-end TLS for ALB→UI and UI→API is NOT implemented by this ZIP (requires approved TLS target/mesh or proxy design, new trust/cert lifecycle, and validation); confidential data/public deployment is forbidden until validated. Synthetic lab may be exercised only on isolated, explicitly approved private test paths. Enforce real ALB-to-UI security group, private subnets and NetworkPolicy where CNI supports; network policy CIDRs alone are not identity or fully portable across NAT. Allow explicit private DB ranges, approved AWS regional endpoints / approved egress destinations and ALB public-key HTTPS endpoints; dynamic AWS public addresses require an approved stable egress/proxy/endpoint design, tested reachability and no broad 0/0 exemption. No unproven PrivateLink claims. Link-local Pod Identity endpoint 169.254.170.23 only; IMDS is not allowed.

A. Publish newly built frontend/backend through prior Module 04 signed CI process, preserve digest pair. Confirm fresh signed release from M07 code; do not enable edge before secure app ready. Follow M06 DEV promotion and artifact evidence. Set approved nonsecret fields in runtime_security/dev.json based on .example, keep QA and PROD disabled. No credential material, no secret values. Submit non-release configuration PR for platform/security review. In current M06, source tree comparison blocks unbaked changes; coordinate secure config and new independently reviewed immutable CMP image; build using scripts/prepare_cmp_context.py and pinned tools, use M06 admin review, patch repo-server only under authorization. Review rendered output and fingerprint. Do not deploy from Bitbucket directly. Disable automated sync temporarily as change owner during reviewed config transition; do not use manual kubectl edits to workload. Ensure prior trusted evidence and exact signed new image lock; app secure smoke runs on sync. Reenable automation only after review and successful tests. No new public exposure in this ZIP.

B. Argo Applications -> studio-analytics-dev -> Diff -> Sync permitted revision -> inspect Deployment/Service/NetworkPolicy/Jobs. CLI read-only: argocd app get studio-analytics-dev; argocd app diff studio-analytics-dev; argocd app wait studio-analytics-dev --sync --health --timeout 300 (approved context). Backend ClusterIP only, UI ClusterIP only with platform-owned edge integration. Smoke validates readiness/version and unauthenticated dashboard denial; positive browser login is a separate required manual evidence step. Backend health is private; edge must not expose version/health if not needed. ALB TLS cert/WAF/target health/security group confirmation required.

C. Browser from allowed test network: unsigned direct UI access should return restricted page, /api/dashboard returns 401. Google valid allowlisted subject signs in, dashboard renders synthetic records; other subject denied. Expired session/logout should require reauthentication; test by waiting approved session expiry or test session invalidation, not manipulating production. Verify TLS certificate hostname, WAF approved non-destructive test, no backend public path, no token in client response, browser storage or logs. No public release until private transport TLS, security approval and all gates validated.

## 5 — rollback and evidence
Do not use an old unauthenticated image behind an active edge. Disable edge access first if restoring local-demo; review data schema and previous lock/CMP config; follow M06 Git revert approvals, sync Argo; do not directly kubectl deploy. Preserve sanitized test status, timestamp, release commit/digest, association IDs (redacted), IAM simulation outcome, Argo health, screenshots with sensitive data excluded. No credentials, client secrets, full subject lists, DB IAM tokens, passwords, DSN or auth header contents. If cloud gate fails, mark blocked, stop promotion, fix and revalidate. Module 08 proceeds only after signed acceptance of applicable external gates.
