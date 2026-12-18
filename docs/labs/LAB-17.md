# LAB 17 — Kubernetes Application Deployment Architecture
**Module 05 • INF-17 • EP-05/US-017/TASK-017**

## Architecture and safety boundary
Conceptual existing production: private EKS application subnets, HTTPS ALB/ACM/WAF, namespace ui Next.js port 3000, namespace api FastAPI port 8000 private ClusterIP; AWS and Databricks integrations later. No production EKS, VPC, ALB, WAF, ACM, DNS or Terraform state is recreated. In isolated DEV sandbox the names are ui-dev/api-dev; QA ui-qa/api-qa; PROD template ui/api only. Frontend and backend are both ClusterIP. Synthetic current application has no authentication; use loopback port-forward only. No backend ingress, NodePort, LoadBalancer, public service, or default cloud edge resource. Pod Identity is later; dedicated ServiceAccounts have auto token mount disabled. ECR pull uses approved node image-pull identity (not CI role, not application IAM).

## Console procedures — authorized sandbox only
1. AWS Console > EKS > Clusters > select dedicated studio-analytics-... sandbox, check status/version, account and region us-east-1. Review tags Project=studio-analytics, Environment=sandbox and ownership. If no existing dedicated sandbox, approved platform owner may create one via EKS > Create cluster, selecting approved Kubernetes standard-support version, private workload subnets, appropriate cluster role/access configuration, endpoint private or restricted access, security groups and budget. Create an approved managed EC2 Linux amd64 node group in private subnets; choose capacity supporting two workloads + rolling surge, ideally multiple AZs. Use existing approved VPC; do not create/reconfigure shared infrastructure in this lab.
2. EKS > Networking, inspect VPC/subnets/SGs/endpoint CIDR. VPC Console > route tables, confirm actual worker subnets not publicly routed and approved NAT/endpoints for image pull. ECR > approved repos; node role minimally authorized for pull, no permanent keys. Check EKS > Add-ons VPC CNI version and network policy support/enforcement, CoreDNS, kube-proxy and metrics-server availability. Exact add-on installation/configuration requires platform approval; do not change production.
3. EKS > Access: learner has named SSO role and scoped sandbox Kubernetes permissions including only the approved objects in dedicated namespaces; creation of new namespaces and inspection of nodes may require temporary platform-owner access. No CI Kubernetes credentials.
4. EKS Console Resources > workloads after deployment > inspect pod images, readiness, services, network policies, HPA. CloudWatch/logging later; do not invent results.

## Read-only CLI preflight
Set approved values in your own shell; no IDs in Git. Use a fresh dedicated kubeconfig file (mode 0600). Avoid default/current production context.
```bash
export AWS_PROFILE="studio-lab-sso" AWS_REGION=us-east-1
export KUBECONFIG="$(mktemp -t studio-eks-kubeconfig.XXXXXX)"
aws sso login --profile "$AWS_PROFILE" # if your approved profile uses SSO
aws sts get-caller-identity
aws eks update-kubeconfig --name "$SANDBOX_CLUSTER" --region us-east-1 \
  --profile "$AWS_PROFILE" --alias studio-lab-dev --kubeconfig "$KUBECONFIG"
CTX=studio-lab-dev
python3 /path/to/infra/scripts/verify_eks_sandbox.py --profile "$AWS_PROFILE" \
 --account "$SANDBOX_ACCOUNT" --cluster "$SANDBOX_CLUSTER" --context "$CTX"
kubectl --context "$CTX" get nodes -L topology.kubernetes.io/zone,kubernetes.io/arch
kubectl --context "$CTX" get ns ui-dev api-dev --ignore-not-found
kubectl --context "$CTX" get apiservice v1beta1.metrics.k8s.io
```
Verify context/CA and ownership; metrics discovery is not proof of actual scaling. The script only checks cluster attachment subnets for public IPv4 auto-assignment, not route or actual worker network. Platform owner must verify routes, SG, CNI and available allocatable resources. Refuse any existing namespace with unfamiliar ownership or unrelated workloads; labels are an additional check not proof of ownership.

## Actual DEV candidate only
Run LAB16 signed sandbox render. Run `python3 scripts/validate_render.py --env dev --mode sandbox --file /tmp/dev-candidate.yaml` in GitOps repo; independently verify ECR signatures/digests. Confirm SHA256 and exact resource set before any apply. Kubeconform and Conftest mandatory; schema version must match approved cluster. If namespaces are new, server dry-run for namespaced resources can fail because dry-run does not persist namespace creation. Have authorized owner review and create only the two namespace objects first (extract reviewed Namespace documents from candidate; no existing namespace edits without review); then validate all resources server-side. Do not apply preview or production manifests.
```bash
kubectl --context "$CTX" apply --dry-run=server -f /tmp/dev-candidate.yaml
kubectl --context "$CTX" diff -f /tmp/dev-candidate.yaml
# diff exit 1 indicates differences, exit >1 is an error.
# Only after explicit platform approval and exact reviewed DEV candidate:
kubectl --context "$CTX" apply -f /tmp/dev-candidate.yaml
kubectl --context "$CTX" -n ui-dev rollout status deploy/studio-analytics-ui --timeout=300s
kubectl --context "$CTX" -n api-dev rollout status deploy/studio-analytics-api --timeout=300s
kubectl --context "$CTX" -n api-dev get deploy,pods,svc,sa,networkpolicy -o wide
kubectl --context "$CTX" -n ui-dev get deploy,pods,svc,sa,networkpolicy -o wide
kubectl --context "$CTX" -n api-dev get pods -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.containerStatuses[0].imageID}{"\n"}{end}'
kubectl --context "$CTX" -n ui-dev port-forward --address 127.0.0.1 svc/studio-analytics-ui 13000:3000
# separate shell
python3 scripts/smoke_dev.py --port 13000
```
Observe runtime imageIDs for UI/API and compare to signed ECR manifest appropriate for architecture (for OCI index, runtime imageID may be platform manifest/config digest; use ECR manifest inspection to establish association, never assume equality of different digest types). Use authorized read-only kubectl logs/events if unavailable. Port-forward is authorized operator access and not a Test of NetworkPolicy. Stops with Ctrl-C. No public exposure.

## Existing ALB and future edge
Review-only examples in examples/edge: internal HTTPS ALB Ingress (would create separate ALB, requires approved ACM/DNS/subnets/inbound CIDR, controller, target security groups and reviewed UI source NetworkPolicy), and TargetGroupBinding for approved dedicated IP target group of existing edge (controller can change target registrations). Do not apply either by default; no auth in the demo. Never modify or recreate existing production edge, listener, WAF, ACM or Route 53. Production edge must be managed through approved owner and LAB28/LAB35 after authentication and validation. No FastAPI ingress.

## Acceptance / DoD / tests
Actual static evidence shows 2 Deployments, 2 ClusterIP Services, 2 separate ServiceAccounts, namespaces, probes and workload hardening per environment. Negative fixtures reject external service exposure, unapproved image or namespace. Live DoD requires reviewed preflight, server dry-run, pod readiness, verified image IDs, UI smoke, private backend check, actual capacity and security review. No guaranteed successful runtime until actual EKS execution.
