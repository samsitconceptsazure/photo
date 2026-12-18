# LAB 30 — Amazon S3 and Bedrock integration
**Epic EP-08 / US-030 / TASK-030.** AWS engineer and QA, 2–3 hours.
## Scenario
Synthetic studio metadata stored in a dedicated private bucket; independently request a bounded summary from an approved Bedrock model. No video/photo/customer uploads or automatic real inference.
![Integration architecture](../diagrams/module08-integrations.png)

## Procedures
1. Run backend pytest tests/test_module08.py -k 's3 or bedrock'; actual Botocore Stubber request shapes and mock negative tests, no AWS credentials.
2. Review [runbook](../module08/OPERATOR-RUNBOOK.md) sections 0,2. Terraform opt in bucket/model only after ownership/price approval. AWS Console S3 verify private access, versioning, AES256, owner enforced; Bedrock model catalog confirm regional Converse-compatible model and permissions. SSM bucket reference matches reviewed profile. No invented model IDs.
3. Review IAM policy for exact bucket get-versioning, PutObject/GetObjectVersion synthetic prefix and exact foundation-model InvokeModel. Deny list/delete/unrelated buckets/models. Secure M08 profile activated through approved M06/07 GitOps flow.
4. Execute operator probes s3 and bedrock once using commands in runbook 4. Validate content hash/version, bounded response; inspect approved CloudWatch/CloudTrail and usage dashboards without logging content. Negative: versioning disabled/mismatch (local fixture), unauthorized resource denied (approved simulation/live), throttling, malformed response and timeout. No blind retry. 
## Acceptance criteria
S3 private versioned, encrypted exact object/version verified; least privilege and bounded Bedrock call, failure handled and no accidental public exposure, independent model path.
## Definition of Done
Local SDK contract tests + reviewed Terraform, real sandbox positive/negative results, budgets and cleanup approved, evidence linked to release and security gate.
