# M09 Cost and cleanup

M09 adds no cloud resources by default; existing CI, AWS, Databricks and artifact/signing costs continue. Local validation is no new AWS cost. Estimate incremental use with approved live pricing (no fabricated quote):

| Item | Estimate method | Control |
|---|---|---|
| CI E2E | number of runs × minutes × runner rate or runner hours | bounded jobs, ephemeral runners, cache downloads only |
| EKS tests | extra test pod-hours × node capacity rate | controlled smoke and mock failures first |
| ECR recovery | retained image/SBOM GiB-month × storage rate | hold prior approved digests; review lifecycle |
| CloudWatch | log ingestion/retention + custom metric/API/alarms × regional rates | approved retentions, redacted logs, bounded intervals |
| S3 | synthetic object versions/requests × prices | no production writes, approved lifecycle |
| Aurora recovery drill | new cluster/instances × hours + storage/I/O and backup | only explicit separate authorization; stop/delete owned restored resources after preservation |
| Databricks/Bedrock | approved fixed synthetic requests or warehouse compute × workspace/model rate | quotas, approved auto-stop, no retries on ambiguous timeout |
| ALB/NAT/EKS/Aurora baseline | existing sandbox hours and data/LCU/I/O | no duplicate infrastructure from module |

Example planning only: 10 E2E runs × 8 min = 80 runner-minutes; 2 extra retained images × 250 MiB ~ 0.49 GiB additional storage. Multiply by actual billing rates. No actual dollar claim. Use AWS Pricing Calculator, provider contracts, confirm budgets before lab. Budgets alert; not a hard cap.

Cleanup: close local port-forwards, terminate only lab processes, delete temporary test directories after preserving redacted evidence. Do not delete Git history, signed release artifacts or still-needed rollback images. Remove isolated test users/temporary WAF test rule and testing namespaces only through owner-reviewed change; do not touch existing ALB, WAF, ACM, EKS, VPC, Aurora, S3 or shared data. Archive access approvals, revoke short-lived operator sessions, clear local token files without logging. Stop owned disposable Databricks workload and other test compute after review. If explicitly authorized PITR drill created a new training cluster, verify identifier, no consumers, data/backup retention and cost owner; DBA removes only verified owned restore cluster and associated instances following separately approved cleanup. Never run blanket terraform destroy or delete shared backups. No M09 Terraform apply or new cost incurred here.
