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

## Incremental Module 04
See [Module 04 runner, toolchain, illustrative costs and cleanup](module04/TOOLCHAIN.md). Estimates are hypothetical planning inputs, not live vendor rates. KMS signing key, runners, evidence retention and optional SonarQube may add costs. No additional cloud resources were provisioned.


## Module 05
See [toolchain, costs and cleanup](module05/TOOLCHAIN-COST-CLEANUP.md) for the isolated EKS sandbox assumptions and an illustrative short-duration estimate; cloud charges are not incurred by local preview.


## Module 06
See [cost and cleanup](module06/COST-CLEANUP.md) for incremental compute/storage, evidence retention and training scope.

Module 07 incremental cost formulas and dedicated cleanup: [COST-CLEANUP](module07/COST-CLEANUP.md). No cloud resources created.

Module 08 incremental cost and cleanup: [COST-CLEANUP](module08/COST-CLEANUP.md). No AWS or Databricks provisioned.

Module 09: no resources added by default. See module09/COST-CLEANUP.md for runner, retained artifact, monitoring and separately approved recovery-drill cost formulas.

## Module 10 incremental observability estimate (training assumptions; not an AWS quote)
Local-only: $0 incremental cloud cost. Sandbox monthly volume example: 21 classic EMF metric time series continuously reported, 5 standard alarms, 1 dashboard, 1 GB application log ingestion, 1 GB query scan, 14-day retention, existing CMK/state bucket reused. At illustrative planning rates $0.30/metric-month, $0.10/alarm-month, $3/dashboard-month, $0.50/GB ingestion and $0.005/GB scan, subtotal $10.305/month before storage, KMS, SNS, state, API usage, Container Insights, tracing and paid integration probes. This is a budgeting illustration, not a verified actual bill; recheck https://aws.amazon.com/cloudwatch/pricing/ and calculator. Additional usage and metrics may materially change cost. Delete approved dedicated monitoring resources after lab; preserve shared state/keys and existing infrastructure. No free tier assumed.
