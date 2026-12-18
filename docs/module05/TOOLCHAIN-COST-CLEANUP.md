# Module 05 — toolchain, cost, operational ownership and cleanup

## Toolchain and prerequisites
- Python 3.12 Linux amd64 and locked PyYAML 6.0.3. From GitOps repo:
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install --only-binary=:all: --require-hashes -r requirements-render.lock
  kustomize version
  kubeconform -v
  conftest --version
  ```
- Reference binaries actually used: Kustomize 5.7.1 (official downloaded SHA256 verified), Kubeconform 0.7.0 and Conftest 0.62.0/OPA 1.6.0, previous verified Module 04 downloads. These are reproducibility references rather than blanket approval; refresh and verify current trusted versions and schema cache before real deployment. Schema target 1.32.0 is a training reference; validate supported EKS version with owners and adjust exact schema target and Pod Security Admission version through reviewed change.
- AWS CLI v2, matching kubectl, approved SSO profile, dedicated EKS sandbox and approved private worker subnets, ECR image pull identity, current supported VPC CNI network-policy implementation, CoreDNS, metrics-server (metrics API), capacity and topology. No AWS CLI/kubectl/Docker daemon/live cluster was available in validation workspace. No Argo installation or runtime identity integration in this module.
- Actual runnable image candidates require Module 04 real release evidence (Trivy and ECR/KMS/Bitbucket gates are still pending; Checkov KMS finding remains). Verify OCI digest association and signed envelope with separately trusted fingerprint. Registry-reference string itself does not establish existence or approval. CI validation requires no AWS creds. 
- Approved cluster owner handles node group, VPC routes, SGs, policies, metrics-server, AWS LB controller, EKS permissions. Existing production infrastructure stays untouched.
 
## Cost estimate and budget
AWS published standard support EKS control plane: USD 0.10/cluster-hour, extended support USD 0.60/cluster-hour. Example standard control plane 24h × 0.10 = USD 2.40; 730h × 0.10 = USD 73.00/month, before worker/infrastructure costs. Extended support 730h × 0.60 = USD 438.00/month. Check current version support and region pricing before creating. Source: https://aws.amazon.com/eks/pricing/ (reference verified 17 Dec 2026).
Illustrative sandbox planning inputs only, not vendor quotes or real bills:
| Item | Hypothetical unit / amount | 24-hour training estimate |
|---|---|---:|
| Standard EKS control plane | 0.10/h | $2.40 |
| 2 Linux EC2 workers | assumed 0.05/h each | $2.40 |
| EBS for worker nodes | assumed $0.10/GB-month, 2 × 20 GB over 24/730h | $0.13 |
| Optional dedicated NAT | assumed $0.045/h excluding data | $1.08 |
| Optional internal ALB | assumed $0.025/h excluding LCU/data | $0.60 |
| Indicative sum (with options) | excludes ECR, NAT processing, LB LCU, transfer, logs, tax, KMS, public IPv4, other resources | $6.61 |
Use AWS Pricing Calculator for actual account/region/worker sizes. Existing approved sandbox may reduce incremental control-plane cost, but compute, data, storage and traffic charges still accrue. Use a dedicated budget alarm, constrain HPA capacity, avoid idle nodes or a dedicated ALB/NAT solely for preview. No charge incurred by local rendering. Do not leave cluster running solely for lab; cluster fee persists even if node group scaled down.

## Cleanup — only authorized dedicated DEV sandbox
1. Stop port-forward, load generator, test probes. Delete any temporary test pod and three temporary policies by exact names, explicitly scoped to ui-dev. Inspect events and records before removing.
2. Review GitOps locks and document final release, retain signed artifact and rollback digests and audit evidence. Do not delete ECR images or KMS key used by other modules.
3. If DEV app resources created in isolated namespaces, review resource list/ownership and remove only those app resources under operator approval. Deleting a namespace removes ALL namespaced resources; only owner may delete ui-dev/api-dev after proving exclusive disposable ownership. Never delete ui/api or QA/PROD. Do not prune shared resources. If using existing approved sandbox, do not destroy cluster/VPC/security groups/add-ons. 
4. If platform created dedicated training cluster and cloud edge, owner cleans only its dependent node groups, target groups/ALB, cluster and dedicated networking following approved Terraform/console plan and AWS dependency order; verify billing and no orphaned volumes/ENIs. Do not delete existing production edge. Retain artifacts and evidence; remove temporary kubeconfig and revoke time-limited sandbox access.
5. For local tests remove only explicitly created /tmp preview/candidate files or temporary directories; no cloud mutation.
 
## References
- Kubernetes declarative Kustomize: https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
- Kubernetes disruptions: https://kubernetes.io/docs/concepts/workloads/pods/disruptions/
- EKS VPC CNI policy enforcement: https://docs.aws.amazon.com/eks/latest/userguide/cni-network-policy-configure.html
- EKS ALB ingress: https://docs.aws.amazon.com/eks/latest/userguide/alb-ingress.html
- EKS cost: https://aws.amazon.com/eks/pricing/
