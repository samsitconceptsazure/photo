# Cost controls and cleanup
This extension creates only IAM role/policy and Pod Identity association in Terraform; no new resource billing assumed for these objects. External EKS, EC2, NAT, ALB, WAF, Aurora, Secrets Manager, SSM (advanced/API usage), KMS, public IPv4, CloudWatch, data transfer and storage may incur billing. Pricing varies by region, tiers and date. The following are planning formulas, not quotes, and exclude prior modules and free tier.

| Item | Estimate method |
|---|---|
| EKS/EC2 | cluster hourly price × hours + nodes × hours × rates |
| Aurora | instance hours or ACU-hours × rate + storage + IO + backup |
| Existing ALB/NAT/WAF | hours × rates + ALB capacity/NAT GB/WAF requests |
| Secrets Manager | active secrets × monthly rate × hours/month + API calls |
| SSM/KMS | advanced parameters, API interactions, key-months, key requests |
| Logging | log ingest, storage, retention and queries |

Estimate with AWS Pricing Calculator in us-east-1 before the experiment; set actual spend limit and tags, AWS Budget alert (notification not a hard stop), and cleanup owner/time. A full stack with EKS, Aurora and NAT is not a free lab. Prefer locally validated fixtures until dedicated sandbox approved. No chargeable resources were provisioned here.

Cleanup order: disable sandbox edge/listener access reviewed by edge owner; stop Argo DEV secure sync, revert reviewed configuration and trusted CMP via M06; ensure no application workloads use role/DB; confirm no shared resources. In workload-identity run terraform plan -destroy -out=m07-clean.tfplan; review only its association/policy/role; apply saved destroy plan after approval. Remove only scoped test CA ConfigMap if no consumers. DBA may drop dedicated role after reviewing dependencies and owned sessions; no DROP DATABASE or shared ownership changes. Configuration admin schedules scoped secret deletion with recovery window per policy (do not force-delete), removes sandbox parameter if unused; KMS keys shared must not be deleted. Remove test Google OAuth app or callback only if owned; revoke test access. Do not delete existing EKS, VPC, ALB, WAF, ACM, Aurora, NAT or shared identity agent. Review billing tags and preserve redacted evidence/state per policy.
