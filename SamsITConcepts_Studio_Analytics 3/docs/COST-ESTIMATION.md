# Planning cost estimates (USD; illustrative, not quote)
Region us-east-1. 24 hours/day; 730 hours/month. Rates checked against public AWS pricing on 2026-12-17; recheck regional calculator before provisioning. No free-tier assumptions; actual usage, discounts, taxes, exchange rates excluded.

| Resource | A local | B shared training | C one enterprise PROD simulation |
|---|---:|---:|---:|
| EKS standard support | 0 | 1 × $0.10/h | 1 × $0.10/h |
| EC2 Linux estimate | 0 | 2 × t3.medium $0.0418/h | 3 × t3.large $0.0835/h |
| NAT | 0 | 1 × $0.045/h | 2 × $0.045/h |
| ALB assumed 1 LCU | 0 | $0.0225 + $0.008/h | $0.0225 + $0.008/h |
| Public IPv4 illustrative | 0 | 3 × $0.005/h | 4 × $0.005/h |
| Aurora Standard Serverless v2 assumed sustained | 0 | 0.5 ACU writer × $0.12/h | 2 ACU writer + 2 ACU reader × $0.12/h |
| WAF 1 ACL, 3 rules | 0 | $8/month | $8/month |
| Route 53 zone | 0 | $0.50/month | $0.50/month |

- Profile B: illustrative base USD 0.3457/h, 8.30/day, 252.39/730-hour month. Fixed monthly items divided by 730.
- Profile C: illustrative base USD 0.9826/h, 23.58/day, 717.33/730-hour month. Fixed monthly items divided by 730.
- Profile A: $0 incremental AWS cloud bill if fully offline; device, electricity and Docker Desktop entitlement separate.
 
B prices total shared cluster, not per namespace. C prices one cluster, excluding separate DEV/QA. Node type and ACU figures are not validated capacity sizing. Resources continue charging when pods stop.

Variable fees **not included**: EBS, Aurora storage/I/O/backups, NAT bytes, cross-AZ/outbound transfer, extra ALB LCU, S3 storage/requests/versions, ECR/scans, DNS queries/domains, WAF requests/premium rules, Secrets Manager/API, SSM advanced parameters, KMS, CloudWatch/Container Insights/X-Ray, CloudTrail, SNS, Bedrock inference, Databricks DBUs/cloud compute, SQL warehouses/serving, Bitbucket minutes and commercial security tools. Do not estimate Databricks/model consumption without usage/entitlement.

**Controls:** set budget alerts at 50%, 80%, 100% of approved spend; notifications aren't spending caps. Tag owner, lab, environment, expiry. Confirm protection and snapshot requirements. Delete only owned sandbox resources: ALB ingress, workloads, nodes, EKS, NAT, EIPs, Aurora, EBS, ECR, S3, WAF and workspace resources as applicable. Retain required backups/evidence; don't delete state until managed resources are gone. Check billing afterwards.

Sources: https://aws.amazon.com/eks/pricing/, https://aws.amazon.com/ec2/instance-types/t3/, https://aws.amazon.com/vpc/pricing/ (NAT example, confirm regional rate), https://aws.amazon.com/elasticloadbalancing/pricing/, https://aws.amazon.com/rds/aurora/pricing/, https://aws.amazon.com/waf/pricing/, https://aws.amazon.com/route53/pricing/, https://calculator.aws/.

Module 03 incremental registry-only storage and cleanup estimate: see [COST-AND-CLEANUP.md](module03/COST-AND-CLEANUP.md). Actual storage and egress require measurement.
