# Module 08 evidence (2026-12-17)
Source baseline: Module07 cumulative ZIP SHA-256 06f3c1dbb9c7df1adbeb217c1a07f8baf9b0d1487262d5758eecffd2cc518863. Three independent repository directories preserved. See PRESERVATION-AUDIT.md.

| Check | Result | Actual evidence |
|---|---|---|
| Dependency lock | PASS, local SHA-256 wheel lock install and pip check | dependency-install.txt, backend.txt |
| Backend tests | PASS, 48 tests and 3 subtests; includes 25 additional cases. Actual SQLite migrations, actual Botocore Stubber request validation, generated local ECDSA prior tests, HTTP TestClient and MockTransport | backend.txt |
| Cumulative unit/governance tests | PASS, 214 methods (9+73+108+24); includes four M08 GitOps methods | cumulative.txt |
| Next.js lint, 4 node tests, build and typecheck | PASS with prior byte-identical package-lock dependency install; no fresh npm ci | frontend.txt |
| Host runtime smoke | PASS, existing UI/API/dashboard and outage/recovery, no Docker/AWS | local-smoke.txt |
| M08 fictional Kustomize render and schema/OPA policy | PASS, 23 resources valid, 184 checks passed (fictional image and config, not applied) | schema-policy.txt |
| PostgreSQL runner | BLOCKED because PostgreSQL server binaries not installed; mandatory CI gate added to script | postgres-runner.txt |
| Terraform formatting and selected text assertions | PASS; provider configuration not validated; independent HCL parser absent | terraform-fmt.txt, terraform-static.txt |
| Terraform init and validate | Provider installation initialized, validate BLOCKED by provider handshake; mock tests included, not run | terraform-validate.txt |
| Checkov scanner | BLOCKED because automated review denied outbound connection to external Prisma Cloud API; no successful scanner evidence; no approved transfer | checkov-status.txt |

Actual local SQLite migrations are not evidence of PostgreSQL DDL transactions, IAM auth, Aurora connectivity or advisory lock. SDK stubs and HTTP mocks are not actual S3/Bedrock/Databricks executions. Docker image build, current artifact vulnerability scans, signed new application images, hosted CI, Argo synchronization, Pod Identity association, cloud infrastructure provisioning, actual Google login, Databricks warehouse/serving/AI Gateway and real external grants still pending. No real credentials or datasets used. Existing historical evidence retained, not reclassified as current. Secure profiles remain disabled by default. Paid probes only via authorized operator; no end-user inference endpoint, no automatic provider routing, no distributed quota implementation. Internal TLS prerequisite remains open. Full deployment must satisfy all gates; no cloud production-ready certification is claimed.

Run the documented commands on approved sandbox infrastructure and record actual evidence per scenario. If Checkov external access is required, obtain explicit organizational authorization or run an approved offline scanner in your environment; this task did not circumvent the block.
Additional signed-CMP demo: PASS actual local Cosign/Kustomize fictional signed evidence and tamper rejection; no cloud images or deployment. See signed-cmp.txt.
