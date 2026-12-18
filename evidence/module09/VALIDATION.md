# Module 09 verification — actual execution versus simulation

2026-12-17, local isolated workspace; baseline Module 08 ZIP. No AWS, EKS, Argo installation, Bitbucket, Google or Databricks workspace deployment was performed. No live test case in 25-case matrix is marked passed.

| Validation | Result / classification | Evidence |
|---|---|---|
| Cumulative unittest regression | 278 actual local tests passed (9 root + 79 app governance + 166 GitOps + 24 infra); 64 new M09 tests compared with M08 (6 application + 58 GitOps). Includes real temporary Git history and fictional policy, ECR and status records | cumulative-final.txt |
| Backend tests | 48 passed, 3 subtests passed; one existing Starlette/httpx deprecation warning. Real local SQLite and mocked SDK/HTTP as classified in M08, not real PostgreSQL/AWS | backend.txt |
| Next.js | Four tests passed, ESLint, production build and TypeScript passed (Node 22.24.0). Reused prior module installed dependencies after package-lock byte equality; fresh npm ci not rerun | frontend.txt |
| Existing host smoke | Actual Next.js standalone and FastAPI loopback HTTP, version/probes, dependency outage, graceful degradation, recovery | ci-e2e-host.txt |
| New HTTP verifier | Actual local version/probe/forwarding/synthetic UI, rejected wrong commit and API outage | http.txt |
| Signed strict CMP demo | Actual offline temporary Cosign signature and Kustomize render; fictional ECR references, approvals and test artifacts. Missing/tampered M09 evidence rejected for QA/PROD, original baseline tests/secret-free outputs, no live artifacts nor approvals | signed-cmp.txt |
| Strict manifests | 66 Kubernetes resources validated with Kubeconform (24 secure DEV rollback, 21 QA, 21 PROD); 528 actual Conftest evaluations pass. Fictional local manifests, not server-side admission or CNI | schema-policy.txt |
| PostgreSQL gate | Attempted; missing approved server binaries, exit 2, not passed | postgres-gate.txt |
| CI E2E gate | Actual host smoke above and six marker checks pass; hosted orchestration, fresh full locked install and full PR→signed release not executed | cumulative-final.txt, ci-e2e-host.txt |
| Recovery | Actual disposable Git history exact ancestor recovery planning, retention/incompatible/freeze denial; strict recovery render no DB migration. No ECR pull, live rollback or data restoration | cumulative-final.txt, schema-policy.txt |
| Security/infra/live | Prior Module 08 Checkov external scan was blocked, not bypassed; Terraform provider still unverified, Docker absent. Actual vulnerability scans, secure QA/PROD provisioning, actual ALB/SSO, signing in approved CI, ECR retention, pod identity, Aurora, S3, Bedrock, Databricks, CloudWatch, full sync broker, RTO/RPO and test evidence pending | Prior module evidence; Module 09 runbook |
| Tracker | 40 labs, 36 delivered implementation materials; 25 distinct cases and 7 recovery cases, all live not run | docs/COVERAGE-MATRIX.csv; docs/module09/TEST-SCENARIOS.csv |

Meaning: gate itself is tested, not the release approved. Fictional fixture content lives in temporary directories and is never an actual approval (scope labels exercise schema only). Independent evidence custodian truth/identity, external operator restrictions, secure profiles and actual target resources are prerequisites. No real project details or credentials in examples. No guarantee of zero downtime or production RTO/RPO.
