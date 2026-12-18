# LAB 14 — Automated Bitbucket continuous integration
**Module 04 / INF-14 / EP-04 / US-014 / TASK-014**

## Three repositories
Application CI owns build/test/publish; GitOps PR owns desired-state lock; infrastructure owns approved Terraform. Argo CD and deployment manifests are later labs. No CI direct Kubernetes deployment. The existing Module 02 schema-v1 release lock stays unchanged.

## Bitbucket console configuration (external)
1. Complete LAB05–08, sync files to existing three private repositories through normal reviewed PRs. Verify protected main, no force push, required reviewers/builds (plan-dependent), no unreviewed modifications to pipeline YAML or security scripts/rules/exception policy. Ensure direct branch protection applies to automation.
2. Repository settings > Pipelines > Enable. Workspace/repo Runners: provision isolated disposable Linux Shell x86_64 hosts (see toolchain). Register four distinct pools/labels in application: studio.analytics.validation (Node/Python, no secrets), studio.analytics.scan (scanners/Python, no secrets), studio.analytics.release (Docker/socket, approved registry network, KMS/AWS via OIDC only), studio.analytics.proposal (Git, Python, Cosign; no Docker/AWS role). Host labels are not security boundaries: **repo write access can modify pipeline YAML**; enforce runner availability/access using protected main and restricted deployments and isolation at runner control plane. If PRs can reach privileged runners, do not enable publication; use dedicated reviewed release repo/runner controls per organization. Disable fork/untrusted execution. No persistent shared writable cache across trust pools.
3. Create deployment environments sandbox-release (test/staging type) and gitops-proposal (later deployment type/order). Restrict both to main and authorized people; confirm custom pipeline manual approval. Configure sandbox-release vars from LAB13. In gitops-proposal set GITOPS_WORKSPACE, GITOPS_REPOSITORY=samsitconcepts-studio-analytics-gitops, CI_PUBLIC_KEY_SHA256 (approved independently), secured GITOPS_REPO_TOKEN. Repository access token scoped to read/write repository and PR write; no merge or direct main permission, never visible to PR/scan runner. Check Bitbucket subscription supports token/required merge checks. Do not use personal credentials or token in URL.
4. Build notification: Pipelines > notifications (user/workspace integration as available) or approved failure webhook, alert team on failed required checks, never send raw secrets. Retain sanitized JUnit, scan summaries, build number, release metadata, signed envelope and SBOM in approved evidence store. Standard pipeline log and artifact retention may be insufficient for audit.
5. Infra and GitOps pipelines require scan pool with Checkov and Conftest/Kubeconform; no apply/sync.

## Day-to-day workflow
```bash
git switch main; git pull --ff-only
git switch -c feature/SIA-14-ci-validation
# edit appropriate code; locally run bash scripts/ci_frontend.sh, bash scripts/ci_backend.sh
git add <reviewed-paths>
git commit -m "SIA-14: validate feature"
git push -u origin HEAD
```
Bitbucket > Pull requests > Create pull request targeting main. PR validators and frontend/backend/security stages in parallel. Frontend npm ci, lint, tests, build/typecheck. Backend locked pip install, Ruff, Pytest/JUnit, line-execution coverage JSON (stdlib, not branch coverage). Use cache solely for npm/pip downloads on unprivileged runners; locks govern dependencies. Review actual CI logs, require green checks and peer approval. On failure update branch and re-run. Merge via protected main; main branch runs same validations, no automatically published image.

## Release
After reviewed change merge and VERSION update per LAB07, authorized maintainer creates annotated tag on protected main HEAD, using actual issue and PR metadata.
```bash
git switch main; git pull --ff-only
RELEASE_TAG="v$(cat VERSION | tr -d '\n')"
git tag -a "$RELEASE_TAG" -m "SIA-14: approved sandbox release"
git push origin "$RELEASE_TAG"
```
Bitbucket > Pipelines > Run pipeline > Branch main > custom release-sandbox; supply RELEASE_TAG, RELEASE_ISSUE, RELEASE_PR. Actual build number auto-derived. Wait for parallel validation. Authorized person manually begins sandbox-release step; it checks exact tagged commit on main, OIDC, scanners, builds, immutable ECR publication, digest, scans and signing. If any step fails, later step cannot run. Do not rerun same immutable version blindly. No automated cleanup/delete. Review evidence, confirm expected release version, SHA, issue, two digests, signatures, scan reports, SBOM. 
Next approved manual gitops-proposal step verifies signed envelope and hashes and opens a DEV-only PR; no merge, no sync. Uses a fresh GitOps clone and precisely changes overlays/dev/release-lock.json, calls M02 validator. Reviewer checks signature evidence via trusted hash then merges only under DEV-approved policy. DEV/QA are proposed; no Kubernetes resources yet. If branch exists, review manually; never force push. Existing manual M02 release-lock command remains available for training simulations, but reviewers must reject unsigned real references under M04 governance (M02 schema does not enforce this itself).

## Tests and DoD
| Positive | Negative |
|---|---|
| PR tests pass separately | Introduce unit-test assertion failure, pipeline stops |
| Feature PR main, issue commit | Wrong commit/branch policy blocks |
| Reviewed main release | Wrong tag, nonmain or dirty clone blocks |
| Two signed digests and evidence | Missing scanner/failed scan/invalid key blocks |
| DEV proposal branch one file | Tampered report or release JSON blocked; existing branch rejected |
| JUnit and coverage visible | Runner timeout exits nonzero, no release approval |
DoD: actual successful and failed Bitbucket runs, reviewed protections/runner isolation, OIDC, ECR signatures and valid evidence, one DEV-only PR, no cluster permissions and no production deployment. Attach log references and screenshots from own sandbox; do not fabricate. Local tests do not prove hosted execution.
