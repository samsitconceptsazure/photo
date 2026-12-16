# LAB 08 — GitOps Repository Structure and Configuration Governance
Module 02 · INF-08 · EP-02 / US-008 / TASK-008 (proposed)

## Objective and business scenario
Git-reviewed desired state instead of CI directly changing Kubernetes. Separate environment release locks; copy complete record DEV → QA → PROD simulation. Restore historic same-environment desired release via new reviewed Git commit. No direct sync or deployment now.

```mermaid
flowchart TD
 A[App release JSON] --> B[DEV lock PR]
 B --> C{DEV evidence review}
 C -->|pass| D[QA PR copies DEV]
 D --> E{QA evidence review}
 E -->|pass| F[PROD simulation PR copies QA]
 F --> G[Independent approval]
 G -. M06 .-> H[Argo sync]
 F --> I[Historical rollback PR]
 I -. M06 .-> H
```

## Prerequisites and structure
LAB05–07; initial GitOps main, simulation release JSON, Git/Python. Sandbox platform proposer and separate two reviewers; release manager merges. base/ reserved for actual UI/API/migrations in M05; overlays/dev,qa,prod each has README and release-lock.json; argocd/ documents future Applications/AppProjects. Initial null means uninitialized. Record contains exact release metadata and change provenance. No secret, no Kustomize deployable manifests in M02; never deploy SIM records. Argo read-only Git later; CI never has prod EKS deploy rights.

## Local end-to-end demo
```bash
python3 scripts/demo_module02.py --out evidence/my-gitops-demo
```
From capstone root inspect first and second releases, final-dev/qa/prod-release-lock.json and gitops history. First release same pair across all, second same pair across all, rollback only prod record to first; QA/DEV stay second. Real offline Git commits, no Argo sync.

## Manual CLI (authorized sandbox)
GitOps repo root, application record created by LAB07:
```bash
python3 scripts/gitops_release.py validate
git switch main
git pull --ff-only origin main
git switch -c promotion/SIA-8-dev-011
bash scripts/promote.sh --env dev --release ../evidence/my-m02/release-201.json --evidence SIM:dev-validation-example
git diff -- overlays/dev/release-lock.json
git add overlays/dev/release-lock.json
git commit -m "SIA-8: propose DEV release"
BASE=$(git rev-parse main); SOURCE=$(git rev-parse HEAD)
python3 scripts/validate_gitops_change.py --branch promotion/SIA-8-dev-011 --destination main --source "$SOURCE" --base "$BASE"
git push -u origin promotion/SIA-8-dev-011
```
Console create PR target main, reviewers and current green check, inspect exact JSON; authorized maintainer merges. Only after DEV accepted, update main:
```bash
git switch main
git pull --ff-only origin main
git switch -c promotion/SIA-8-qa-011
bash scripts/promote.sh --env qa --evidence SIM:qa-regression-example
git diff -- overlays/qa/release-lock.json
git add overlays/qa/release-lock.json
git commit -m "SIA-8: propose QA release"
git push -u origin promotion/SIA-8-qa-011
```
After QA PR reviewed and merged:
```bash
git switch main
git pull --ff-only origin main
git switch -c promotion/SIA-8-prod-011
bash scripts/promote.sh --env prod --evidence SIM:prod-approval-example
git diff -- overlays/prod/release-lock.json
git add overlays/prod/release-lock.json
git commit -m "SIA-8: propose PROD simulation release"
git push -u origin promotion/SIA-8-prod-011
```
Require two independent authorized reviewers for GitOps, including production. Evidence reference is not proof; review actual test and approval evidence later. CI checks exactly one lock diff and complete upstream match in destination; if main advances, regenerate after updating and review again. QA/PROD cannot supply external release record. All actual environments proposed and isolated. Never create real deploy from this JSON.

## Verify digests after three approved merges
```bash
git switch main
git pull --ff-only origin main
python3 scripts/gitops_release.py validate
python3 - <<'PY'
import json
from pathlib import Path
locks=[json.loads(Path(f"overlays/{e}/release-lock.json").read_text())["release"] for e in ("dev","qa","prod")]
assert all(locks) and locks[0]==locks[1]==locks[2]
print("Identical release record across three simulation environments")
PY
git log --oneline -- overlays/prod/release-lock.json
```
Envs intentionally differ during promotion/rollback; equality required for selected release at promotion time, not forever.

## Rollback exercise
Promote second simulated release from LAB07. Record older approved prod SHA in main history:
```bash
git switch main
git pull --ff-only origin main
git log --oneline -- overlays/prod/release-lock.json
export PREVIOUS=REPLACE_WITH_ACTUAL_OLDER_FULL_40_HEX_SHA
git switch -c rollback/SIA-8-prod-restore
bash scripts/rollback.sh --env prod --previous "$PREVIOUS" --evidence SIM:rollback-compatibility-reviewed
git diff -- overlays/prod/release-lock.json
git add overlays/prod/release-lock.json
git commit -m "SIA-8: propose prior release"
git push -u origin rollback/SIA-8-prod-restore
```
Review and merge new PR, verify historical release unchanged. A Git revert-style new lock change, not git reset or kubectl rollout undo. Does not restore database/data. Check backward compatibility before real rollback in later modules.

## Tests/evidence
| Test | Expected |
|---|---|
| T08-01 exact promotion | pass local |
| T08-02 QA/PROD before upstream | denied |
| T08-03 QA/PROD external record | denied |
| T08-04 changed upstream digest / wrong evidence mode | denied |
| T08-05 feature modifies lock / multiple file promotion | denied |
| T08-06 historic exact rollback | pass local |
| T08-07 invalid/current/uninitialized revision | denied |
| T08-08 real Bitbucket approvals + Argo drift | future |

See evidence/module02 local unit + demo and traceability register. Actual sandbox: capture PR diff, successful policy build, reviewers and merge hash. Argo repo credentials/app details and Synced/Healthy/OutOfSync later M06; this does not establish live drift detection.

## Troubleshooting and security
Upstream uninitialized: finish review/merge prior stage. Stale branch: update from main, regenerate and rerun review. Bad lock schema: restore known record, never manually alter digest. Wrong rollback commit: inspect Git history. No credential values in Git; config references later M07. Governance changes require specific reviewers; script itself is not auth boundary.

## Acceptance criteria / DoD
Valid isolated locks, exact digests per promotion, negative cases blocked, history rollback validated, no deployment from CI, reviewer checklist and evidence retained. Real PR approvals, manifests, Argo reconciliation pending. Local cost $0 AWS; no cloud cleanup. Interview: Git history enables desired-state recovery; registry retention and data compatibility determine actual recovery.
