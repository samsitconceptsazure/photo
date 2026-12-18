# Three independent repository designs
Each root can become a separate Git repository during LAB 05. No remote is assumed and nothing was pushed.
 
App: frontend/ (Next, unit and UI tests; Dockerfile), backend/ (FastAPI, tests, migrations; Dockerfile), scripts/ (build, release metadata, smoke), security/ (scan policies/exception controls), databricks/ (training SQL/notebooks), compose.yaml, bitbucket-pipelines.yml. Developers write feature branches; protected main; CI only pushes registry and proposes GitOps changes. 
 
GitOps: base/frontend, base/backend, base/migration, base/network, base/reliability, overlays/dev, overlays/qa, overlays/prod, argocd/projects and applications, scripts/promote.sh and validate.sh. DevOps proposes reviewed changes. Argo read-only Git credential reconciles approved target destinations. Prod protected by release approval; no direct CI kubectl.
 
Infra: bootstrap/, modules/network, eks, ecr, edge, ci-oidc, identity, aurora, s3, config, monitoring; environments/dev, qa, prod; scripts/discover.sh and later validate/cleanup; bitbucket-pipelines.yml. Cloud owner owns state, separate plan/apply roles, permissioned policy approval. For shared-cluster profile B use one cluster state and workload namespace configs, not three Terraform states managing the same cluster.

Directories of future components are plans; an empty directory is not implemented code. Actual files can be listed in REPOSITORY-TREE.txt.

Module 03 implements independent Docker and ECR artifacts. Infrastructure environments/artifacts has separate state for training repositories; do not duplicate or adopt prior owned infrastructure. Source CI remains policy-only; full Bitbucket publishing through OIDC in M04. GitOps releases consume exact digest pairs via unchanged schema-v1 locks.
