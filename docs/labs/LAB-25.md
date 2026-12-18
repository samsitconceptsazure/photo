# LAB 25 — EKS Pod Identity and Workload Authentication
**Epic EP-07 / US-025 / TASK-025.** Role: Platform engineer + security reviewer. Approximate learner time: 2–3 hours excluding sandbox setup.

## Business scenario and design
FastAPI needs AWS authorization to read only its own config and connect to an approved database user. The frontend doesn't need AWS permissions. Bitbucket uses separate OIDC role; ECR pull uses node role; Argo uses Kubernetes API identity. Each role is independently governed. A pod gets injected token/URI from EKS, calls node agent and receives rotating temporary scoped credentials via EKS Auth. No static keys or IRSA fallback.
![Identity and trust](../diagrams/module07-identity.png)

## Procedure
1. Complete Module06 setup and review [operator runbook](../module07/OPERATOR-RUNBOOK.md) sections 0–2. Use the DEV namespace only, platform prerequisites must precede runtime use. Check agent, node permissions and supported CNI. Inspect existing role/association ownership.
2. In AWS console EKS > cluster > Add-ons verify Pod Identity agent installed and healthy; IAM > role trust inspect service principal, STS actions and request tag restrictions. EKS > cluster > Access > Pod Identity association inspect exact namespace/serviceaccount. CLI commands and Terraform steps are in runbook.
3. Create/review runtime resource references as LAB26; use Terraform root to plan exactly role, policy, association; review scope and approved saved plan with separate approver. Apply only in verified sandbox. No frontend association.
4. After LAB28 enabled secure rollout, verify pod has injected env variable names and expected caller identity using redacted command; check frontend and hooks lack association. Observe credential provider refresh using workload operation over time (do not expose creds).
5. Run actual host tests: from backend directory python -m pytest -q tests/test_module07.py -k 'provider or role'. Run GitOps tests via root script. Use IAM simulation for negative resource tests and confirm actual allowed API operation with synthetic resources.

## Acceptance criteria
- Exact tagged sandbox cluster role with conditions on EKS cluster ARN, namespace and SA.
- Successful backend temporary container-role provider and matching caller identity; UI/CI/node identities separate.
- Static creds, wrong token URI, wrong role/account and endpoint overrides rejected; unapproved actions denied.
- No actual permissions for S3/Bedrock until LAB30, no secret write, DB master, ECR or kubectl deployment.
## Definition of Done
Local unit and manifest tests green; reviewed Terraform plan, association evidence, live identity success and negative restricted-resource checks recorded; risks resolved and signed off by security/platform. If live not performed, mark external validation pending. No credential values retained.
