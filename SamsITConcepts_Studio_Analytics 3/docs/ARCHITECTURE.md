# Architectural design (target/proposed)
 
See Mermaid diagram files in diagrams/. Route 53 resolves DNS; not part of the HTTP request path. Existing source architecture is separate from capstone. WAF attaches to ALB and ACM terminates TLS. ALB forwards only to frontend targets. FastAPI has no public ingress. Actual target type, HTTP/TLS to pod, DNS, AZs and permissions require validation.

CI only publishes ECR artifacts and updates GitOps via reviewed changes. DEV auto-sync, QA promotion and PROD simulation gated. Each environment has overlay, Argo app, and test evidence. Sign/verify registry digest; only approved artifacts promoted. Bootstrap/platform admin separate from workload release.

## Data model
Customer 1:N Order; Order 1:N OrderItem; Product 1:N OrderItem; Order 1:N SalesTransaction. Document metadata stores object key and version, not public URL. Audit event stores actor/action/outcome/release/timestamp. Revenue derives from paid transactions using decimal currency, not floating point. Databricks training data has isolated synthetic identifiers, ingestion pipeline, separately authorized read-only catalog access.

## Identity
Image pulls use node/execution role, not Pod Identity. FastAPI and frontend use different ServiceAccounts; backend role only authorized services. Separate migration principal, rds-db:connect for precise DB resource/user and SQL grants. IAM database token only establishes new connections; secure TLS and fresh token on pooled connection creation. Master secret unavailable to app role. No permanent AWS keys in CI. Google user session is not AWS federation. Databricks service principal separate.

## Delivery prerequisites
Read-only discovery first. Owners approve exact target account, repo, network, region, domain, state bucket, roles, CI claims, cluster version, DB auth, model and workspace entitlements. Saved plan review and separate apply. Argo PreSync migration prerequisites must exist beforehand via separate prerequisite app/bootstrap, not ordinary Sync wave. PostSync smoke uses non-destructive calls. Git revert never automatically restores data.

Technical sources for conceptual controls: https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html and https://argo-cd.readthedocs.io/en/latest/user-guide/sync-waves/. Validate version compatibility and policy in your training account.
