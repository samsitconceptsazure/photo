# Guided program validation (2026-12-18)

All ten local projects reached LOCAL_COMPLETE; verified 10 consecutive checkpoint links and evidence hashes. This is an authoring-environment execution record, not an AWS deployment or learner's acceptance. The original Module 10 evidence is unchanged. The new evidence directory contains the ten runner transcripts and private-run snapshots (not active runtime state). Each checkpoint hashes its actual stage logs and fixtures and links the previous checkpoint. Every external gate remains pending.

## Actual local actions and tests

| Project | Executed local validation | External scope not executed |
|---|---|---|
| 01 | Pinned dependency checks; frontend lint, tests, production build and typecheck; 8 backend tests + 3 subtests; standalone HTTP synthetic dashboard and API outage/recovery | Real inventory and owner/access signoff |
| 02 | Initialized three local repos, disposable Git governance exercise with example events; 68 unit tests across bootstrap, audit, release metadata and policies | Bitbucket workspace, merge restrictions, actual PRs |
| 03 | Frontend build, backend 8 tests + 3 subtests, 16 artifact tests, real loopback runtime | Docker daemon/container builds, ECR creation/publication/scans, Terraform plan/apply |
| 04 | CI shell syntax, 34 module-specific tests, 33 source-policy tests, 8 backend tests + 3 subtests and frontend checks | Bitbucket Pipelines OIDC and hosted scanner runs |
| 05 | Kustomize, Kubeconform and Conftest on three previews (61 resources), 46 unit tests; offline signature/tamper fixture | EKS, ALB, actual workloads, HPA, rollout |
| 06 | Offline signed CMP demo, reconciliation/sync-wave fixture, Argo preview/schema/policy, 41 unit tests | Real Argo CD installation, repository and cluster sync |
| 07 | Secure DEV profile preview (23 valid resources), 15 backend and 5 GitOps unit tests | Pod Identity, real secret access, Google login and Aurora IAM |
| 08 | Migration/integration preview (23 valid resources); 25 backend and 4 GitOps tests with local SQLite and mock integrations | PostgreSQL server/Aurora, live S3, Bedrock and Databricks |
| 09 | Frontend build/tests; 51 backend tests + 3 subtests; 64 unit tests, signed assurance and rollback fixture, real loopback HTTP smoke; 66 schema-valid preview resources | Actual QA/production approval, rollout, migration/rollback |
| 10 | 286 governance/regression tests (12 + 79 + 167 + 28), 51 backend tests + 3 subtests, frontend build/lint/tests/typecheck, Ruff, real loopback telemetry smoke, 40 tabletop scenarios and 170 proposed Jira issues | Live telemetry/CloudWatch, incident notifications, Jira, operational acceptance |

The orchestration unit suite has 13 passing tests; it uses fake stage callbacks to test stage order, reentry, source/evidence tamper handling, predecessor linkage, lock and external declaration classification. Syntax checked 60 stage wrappers plus the master shell script. Verified no broken relative links in the 10 integrated manuals or master guide. Terraform v1.12.2 formatting check passed (not provider plan or apply). Original source lock versions were verified against reused local dependency caches; a network-fresh dependency install was not tested. Docker, PostgreSQL server binaries, AWS CLI and kubectl were unavailable; optional container/PostgreSQL execution was not requested or tested.

## Proof boundaries

- Local HTTP traffic, local Git operations, unit-test commands, schema/policy tools and offline signing commands actually ran in the authoring environment. The test inputs are synthetic. The standalone app runs in local-demo mode.
- All fictional account/image references, local promotion/rollback, drift, access denial, external-service mock responses, incident drills and backlog items are fixture or simulation evidence, not observed cloud events. Do not deploy them.
- No cloud resources were created, altered or destroyed. No hosted CI was triggered and no private repository was pushed. No real database, model endpoint, Jira or approval system was accessed.
- Existing production is reference architecture only. The live cloud/hosted steps are intentionally explicit, reviewable operator procedures, not autonomous apply/destroy/sync. All 40 curriculum scenarios are mapped; that is coverage of instructional content, not claim of 40 live executions.
- The external reviewer declaration is user-provided and structurally checked, not independently authenticated and not deployment authorization.
- Learner checkpoints must be created by running the program; the evidence snapshot must not be copied to .guided-state.
