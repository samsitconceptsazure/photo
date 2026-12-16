# SamsITConcepts Studio Analytics
## Enterprise AWS CI/CD and GitOps capstone — milestone 03 / 10
**Status:** Foundation, source-control governance and container/ECR implementation, not the final 40-lab implementation. No cloud, Bitbucket, Google or Databricks resources have been created. PROD means isolated production simulation, never Studio Intelligence production.

1. Read [Project blueprint](docs/PROJECT-BLUEPRINT.md), [architecture](docs/ARCHITECTURE.md) and [cost estimate](docs/COST-ESTIMATION.md).
2. Review [source audit](docs/SOURCE-AUDIT.md), [40-lab roadmap](docs/COVERAGE-MATRIX.csv), and [project state](docs/PROJECT-STATE.md).
3. Follow [Module 01–03 lab manuals](docs/labs/README.md) in order.
4. Follow [QUICKSTART.md](QUICKSTART.md) to start the local application starter. It exposes health, release and a synthetic dashboard, not authenticated enterprise features.
5. Run Module 02 local tests and offline demonstration; complete the [Bitbucket setup](docs/module02/BITBUCKET-SETUP.md) and [external evidence checklist](docs/module02/EXTERNAL-EVIDENCE-CHECKLIST.md) in your sandbox before declaring hosted governance complete. Continue with LAB09–11; follow the [container lifecycle](docs/module03/CONTAINER-LIFECYCLE.md), [ECR runbook](docs/module03/ECR-RUNBOOK.md) and [external evidence checklist](docs/module03/EXTERNAL-EVIDENCE-CHECKLIST.md). Real Docker, Terraform provider and AWS validation pending. Continue to extend these repositories in Module 04.

### Independent repositories
- samsitconcepts-studio-analytics: application, tests and source CI.
- samsitconcepts-studio-analytics-gitops: Kubernetes desired state; only Argo CD reconciles workloads.
- samsitconcepts-studio-analytics-infra: approved Terraform changes and state (no live infrastructure yet).

All identifiers are proposed examples. Do not put credentials or downloaded inventory into Git. Use private repositories and a separate sandbox AWS account.
