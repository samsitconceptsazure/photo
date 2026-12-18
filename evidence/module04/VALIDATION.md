# Module 04 Validation Record
## Classification
All actions were local to an isolated workspace on 17 Dec 2026 (IST). No AWS account, ECR, KMS, STS or Bitbucket service changes; no Docker daemon or Kubernetes deployment. Mocked report/claim tests and Git fixtures are deliberately labeled. This is not a security certification or production release approval.
 
| Area | Actual result / evidence |
|---|---|
| Cumulative offline regression | 118 unit tests (9 root + 73 app + 25 GitOps + 11 infra), all passed. 34 new tests beyond M03; includes simulated OIDC JWT claims, exception, missing scanner failure, signature/hash fixtures and actual local Git proposal with fictional registry references. |
| Frontend | Actual npm ci, ESLint, 3 tests, Next.js production build, TypeScript checks passed via ci_frontend.sh. |
| Backend | Actual hash-locked install from prior wheel cache, pip check, Ruff, 8 Pytest tests and 3 subtests passed via ci_backend.sh; JUnit and stdlib line-execution report. 19 of 37 traceable lines in main.py; not branch coverage or a mandated threshold. TestClient deprecation warning remains. |
| Gitleaks | Actual clean source snapshot and a synthetic patterned secret were tested (exit 1 on synthetic). Initial sequential example did not trigger scanner; replaced with random synthetic value, never a real token. No raw finding in retained artifact. |
| Semgrep | Initial isolated dependency incompatibility, fixed by compatible local dependency; first directory invocation reported zero targets, corrected with no-git-ignore and explicit nonempty-target gate. Actual 11 source targets, 0 local-rule findings; synthetic eval blocked (exit 1). Only three local rules, not comprehensive SAST. |
| Syft | Actual source-directory CycloneDX report, 8 backend source components. This is not a built container image SBOM. |
| Cosign | Actual local ephemeral key sign-blob and verify-blob, altered payload rejected. Signing key was never retained. OCI image signature/KMS/registry verification pending. No transparency log; cryptographic public-key validation remains mandatory. |
| Kubeconform + Conftest | Valid fictional Deployment schema passed; OPA policy accepted fixture and rejected fictional api LoadBalancer (exit 1). No real Kubernetes resource deployed. |
| Checkov | Actual strict IaC gate: 28 module checks passed/2 failed; environment scan 38 passed/2 failed (same two ECR resources). CKV_AWS_136 requires KMS; Module 03 deliberately retains supported AES256 option. No blanket skip. Security reviewer must decide dedicated approved KMS configuration/plan or formal exception outside shipped strict gate. No production change. |
| Trivy | Download attempts returned HTTP 404; actual integrated source wrapper exited 2, no PASS report. JSON severity/exception/secret fixtures tested, no live vulnerability scan result. |
| Terraform | v1.12.2 fmt and init with locked 6.14.0 provider successful; validation blocked by provider plugin handshake in this environment. Terraform test fixture supplied but not executed. Plan/apply pending approved sandbox. |
| Pipelines | Three YAML files parse, shell scripts syntax checked. Hosted runner isolation, deployment permissions, actual Bitbucket schema and run require external testing. No actual PR opened remotely. |
| SonarQube / OWASP ZAP | Optional config/local runner procedures provided; external server/local runtime scanner required. |
 
Evidence files in this directory are original local tool outputs unless indicated as fixture in scenario ledger. Previous Module 01–03 evidence preserved. Test fixture registry URIs, UUIDs and token claims are fictional; never use them as credentials. No signed real image digest record exists in this package. 
 
## Open risks before live use
1. Resolve strict Checkov KMS findings without silently replacing existing resources.
2. Supply approved Trivy binary + updated DB, scan source and actual two images, review findings; SBOM and signed envelope must be produced by secure execution.
3. Review exact OIDC issuer, audience, deployment environment restrictions, ECR scope, KMS key policy, provider ownership and actual Terraform plan. Run live allowed/denied tests.
4. Confirm isolated Bitbucket runner pools cannot be selected by untrusted PRs, configure protected main and required reviewers/merge checks; verify hosted deployment scope, manual triggers and artifacts. If isolation cannot be guaranteed leave sandbox release disabled.
5. Validate Cosign OCI signature format with immutable ECR and signature retention (failed/repeated signatures do not overwrite immutable tags); test real KMS signature and envelope verification by approved independent public key hash. Review lifetime of OIDC token and timeout.
6. Review exact source package vulnerability policy, expand approved SAST and manifest policies, optional Sonar/ZAP, external audit evidence retention. M05 introduces actual deployable manifest validation and runtime enforcement later.
7. Existing manual M03 and M02 training paths retain functionality; real unsigned releases must be denied by protected reviewers, not automatically by schema-v1 lock parser. No direct deployment is implemented.
