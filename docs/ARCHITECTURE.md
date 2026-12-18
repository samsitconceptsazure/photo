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


## Module 05 — Configured Kubernetes sandbox architecture
See [private workload diagram](diagrams/m05-kubernetes.png) and [promotion diagram](diagrams/m05-promotion.png). These are proposed sandbox controls, not observed infrastructure. DEV/QA namespaces isolated; production overlay review-only. No public access to unauthenticated demo.


## Module 06 proposed Argo CD architecture
See [Argo CD architecture](diagrams/m06-argocd.png) and [sequencing](diagrams/m06-waves.png). Argo CD CMP verifies signed lock and exact approved manifest tree; independent evidence storage, restricted project, no production access, DEV auto / QA and PROD simulation manual. Existing customer environment untouched.

## Module 07 target extension (proposed, isolated DEV)
See [identity diagram](diagrams/module07-identity.png) and [security flow](diagrams/module07-security.png). Existing reference AWS resources are not recreated. New opt-in secure DEV configuration uses ALB Google OIDC assertion validation at the private backend, Pod Identity only on API, Secrets Manager/SSM and private Aurora IAM TLS. No public API, no CI deploy. Internal HTTP lab hops are explicitly synthetic-only; production-grade internal TLS and edge/network ownership remain external gates.

## Module 08 target extension (proposed DEV sandbox)
[Migration sequence](diagrams/module08-migration.png) and [integration architecture](diagrams/module08-integrations.png). No shared infrastructure recreation. Dedicated migration Pod Identity only connects migration user; API read-only synthetic data and exact optional integration rights. Separate Databricks OAuth service principals and independently validated model endpoints. No runtime credentials in Git, direct CI-to-EKS, public backend, automatic provider routing or general public inference.

## Module 09
M09 extends signed artifact custody into independent test/approval records bound to release lock/config/envelope. Window PreSync -5 precedes migration; strict rollback metadata-only. Read-only current revision/rollout and HTTP checks, reviewed edge telemetry gate. Existing secure DEV only; no secure QA/PROD until separately approved. See diagrams/module09-release.png and module09/README.md.
