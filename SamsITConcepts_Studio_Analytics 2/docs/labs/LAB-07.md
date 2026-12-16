# LAB 07 — Release Versioning and Artifact Traceability
Module 02 · INF-07 · EP-02 / US-007 / TASK-007 (proposed)

## Objective and architecture
Trace Jira issue, Git SHA, merged PR, annotated tag, build number, independent frontend/backend image digests, GitOps commit, future Argo CD revision and Kubernetes release. Semantic version major breaking / minor compatible feature / patch compatible fix. v1.2.3 is illustrative. Git SHA identifies code; registry digest identifies image manifest bytes. A tag alone is not immutable content; ECR tag immutability configured LAB11. Build once, promote same digests.

```mermaid
flowchart LR
 Jira --> SHA[Approved SHA]
 SHA --> PR[Merged PR]
 PR --> Tag[SemVer release]
 Tag --> Build[Build number]
 Build --> Digest[UI plus API sha256 digests]
 Digest --> Record[Release JSON and env]
 Record --> GO[GitOps revision]
 GO -. later .-> Argo[Runtime revision]
```

## Prerequisites
LAB05/06; approved main, release manager role, Git/Python. VERSION starts 0.1.0, separate from dependency versions. vMAJOR.MINOR.PATCH[-prerelease] allowed; build metadata intentionally excluded. No ECR calls now. App scripts/release_metadata.py, release-metadata.sh, release_contract.py, release_env.py and tests/test_release_metadata.py.

## Offline CLI
From root:
```bash
python3 scripts/demo_module02.py --out evidence/my-release-demo
```
Inspect release-101.json, release-101.env, demo-audit.json. Real local Git SHA and historical references; deliberately fictional PR/build IDs, ECR account 000000000000 and deterministic synthetic digests. Simulation records must never deploy.

## Manual workflow in authorized sandbox application repo
```bash
git switch main
git pull --ff-only origin main
git switch -c feature/SIA-7-release-011
printf '0.1.1\n' > VERSION
git add VERSION
git commit -m "SIA-7: prepare release v0.1.1"
git push -u origin feature/SIA-7-release-011
```
Console create PR to main, review and approve; maintainer merges. On verified approved main as release manager:
```bash
git switch main
git pull --ff-only origin main
git status --porcelain
git tag -a v0.1.1 -m "Training release v0.1.1"
git show --no-patch v0.1.1
git push origin v0.1.1
mkdir -p ../evidence/my-m02
python3 scripts/release_metadata.py --tag v0.1.1 --issue SIA-7 --pr 101 --build 201 --source-repository training/samsitconcepts-studio-analytics --mode simulation --output ../evidence/my-m02/release-201.json
python3 scripts/release_env.py ../evidence/my-m02/release-201.json --output ../evidence/my-m02/release-201.env
```
Replace example issue, PR/build numbers/workspace, and version with actual sandbox metadata. Must be clean, new annotated tag at HEAD, VERSION matches, main contains tagged commit. JSON authoritative; env non-secret release metadata for runtime APP_VERSION, GIT_COMMIT, BUILD_NUMBER later. Output outside repo; exclusive creation, no overwrites. Do not reuse tag. Local main ancestry isn't cloud approval evidence.

## Real registry-reference mode (later M03)
After authorized push to ECR: --mode registry-reference with --frontend-repository, --frontend-digest, --backend-repository, --backend-digest. Supply full registry repository URI without tag and actual sha256 digest from registry. Syntax checks only; registry presence, actual repo identity, PR association, scan policy, image signatures and SBOM separately validate. AWS Console ECR → Repositories → Images or describe-images after LAB11; no AWS resource here. No actual image built or signed.

## Bitbucket console / evidence
Repository Commits and Tags: confirm annotated tag and merged SHA; PRs: capture ID, issue link and actual source revision; Pipelines: build number/trace. Jira release reference. Later Argo app history and runtime digest; manifest index may differ from platform image ID. Keep non-secret JSON and build evidence; do not log tokens. Traceability register ../module02/TRACEABILITY-REGISTER.csv.

## Tests
| Test | Expected |
|---|---|
| T07-01 clean main annotated matching tag | full SHA, two digest refs |
| T07-02 dirty, lightweight, wrong tag/HEAD/VERSION or feature tag | denied |
| T07-03 malformed SemVer, mutable image tag, invalid digest or extra field | denied |
| T07-04 placeholder/synthetic digest in registry-reference mode | denied |
| T07-05 local tag delete attempt | rejected by local bare server |
| T07-06 actual ECR + build/PR link + SBOM/signature | later pending |

Local logs and release files in evidence/module02. Tag restriction on hosted Bitbucket requires policy and permissions; not assumed to be enforced by branch restrictions.

## Troubleshooting and security
Wrong tag: investigate and create next approved version; don't move published tag. Main absent: fetch approved remote, do not fake main. Dirty tree: inspect and commit legitimate changes. ECR invalid: fetch actual digest later; do not bypass validation. Protect tag creation by release authority; immutable ECR digests plus retention later. No embedded credentials.

## Acceptance criteria / DoD
Versioned commit, annotated tag, valid two-image record and release.env, positive/negative test evidence, reviewer verifies identifiers. Actual registry, authentic PR/build proof and signatures remain pending. Local cost $0 AWS; future ECR charges apply. Retain older references. Interview: tags can move; record and promote repo@sha256 plus repository provenance, not rebuild for each environment.
