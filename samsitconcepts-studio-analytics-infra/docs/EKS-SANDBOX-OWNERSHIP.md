# Module 05 infrastructure boundary
This module uses a separately approved training EKS cluster if available. Neither
the existing Studio Intelligence production VPC/EKS/ALB/ACM/WAF nor their Terraform
state is recreated, imported or modified. LAB03 discovery and LAB11 ECR remain.
verify_eks_sandbox.py is read-only: explicit account/profile, tagged dedicated
cluster, endpoint and CA comparison, no unrestricted public control-plane endpoint,
namespace collision checks, amd64 capacity, CoreDNS and metrics discovery.
It does not prove private node routing, private API network reachability, policy
enforcement or autoscaling. Collect evidence from cloud/platform owners. Existing
cluster may have different labels or DNS suffix; adapt only through reviewed config.
A dedicated lab may be provisioned by an authorized cluster owner via console or
organization-approved infra workflow; costs, state ownership and teardown separately
approved. Cloud infrastructure pipeline remains ownership-reviewed and LAB40 planned.
