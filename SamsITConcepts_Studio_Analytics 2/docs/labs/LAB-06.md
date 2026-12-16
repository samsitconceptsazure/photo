# LAB 06 — Git Branching and Pull Request Governance
Module 02 · INF-06 · EP-02 / US-006 / TASK-006 (proposed)

## Objective and business case
A developer adds a dashboard feature, a second corrects a bug, a critical defect needs hotfix. Require tracked issue, green checks and independent review. Keep protected main as sole integration branch; environment promotion uses GitOps overlays.

```mermaid
flowchart LR
 Main[Protected main] --> Branch[feature / bugfix / hotfix]
 Branch --> PR[PR to main]
 PR --> Check{Policy and tests}
 Check -->|fail| Fix[Fix and resubmit]
 Fix --> Branch
 Check -->|pass| Review{Independent review}
 Review -->|rejected| Fix
 Review -->|approved| Main
```

## Prerequisites and files
LAB05 initial commit, approved sandbox owner, separate developer and reviewers. Real cloud checks require Bitbucket entitlement; no AWS. All three contain scripts/validate_pr.py, tests/test_source_policy.py, bitbucket-pipelines.yml, .bitbucket/pull_request_template.md. Policy checks require full Git SHA, latest destination ancestry, valid branch, nonempty linear commit range and same issue key. Only governance tests now; not full app/security gates. Read ../module02/BRANCH-POLICY.md.

## Console procedures
Repository More actions (…) → Settings → Branch restrictions; exact main rule deny direct push, force/rewrite, deletion; restrict merges to authorized human maintainers. App minimum 1 peer review; GitOps/infra 2; require successful build on most recent commit, no failed/in-progress builds, resolved tasks, no changes requested. Require fresh approval after new source commits; Premium prevent merge with unresolved checks. Review project restrictions too. Without enforcement, restricted maintainer manually verifies checks; do not treat warnings as blocks. Default reviewers and merge strategies under PR settings. Enable Pipelines for each repo. Review branch-dependent PR template; governance code can be modified in PR, needs platform/security review.

## CLI feature workflow
In app directory after initial main commit:
```bash
git switch main
# Approved remote only:
git pull --ff-only origin main
git switch -c feature/SIA-6-dashboard-notes
printf '# Dashboard change note\nSynthetic data only.\n' > docs/dashboard-change.md
git add docs/dashboard-change.md
git commit -m "SIA-6: document dashboard change"
BASE=$(git rev-parse main)
SOURCE=$(git rev-parse HEAD)
python3 scripts/validate_pr.py --branch feature/SIA-6-dashboard-notes --destination main --source "$SOURCE" --base "$BASE"
python3 -m unittest discover -s tests -v
git push -u origin feature/SIA-6-dashboard-notes
```
Omit pull/push for local validation. In Bitbucket Create → Pull request, source feature branch, destination main; add issue-key title, reviewers and test evidence. Review diff, passing pipeline and resolved tasks. Independent approver reviews; maintainer merges. Confirm merge hash and pull latest main. Prefer fast-forward only; if using squash preserve Jira title. If main advances rebase and obtain fresh approvals. Use new branch instead of rewriting shared history.

## Bugfix and hotfix
bugfix/SIA-124-fix-query or hotfix/SIA-125-restore-health from current main, matching commit subject, same checks/PR/review. Expedite response time, not bypass governance. Patch release in LAB07; GitOps approved promotion later.

## Positive and negative tests
```bash
python3 scripts/validate_pr.py --branch fix/no-ticket --destination main --source "$SOURCE" --base "$BASE"
# Expected exit 2.
python3 scripts/validate_pr.py --branch feature/SIA-99-wrong-key --destination main --source "$SOURCE" --base "$BASE"
# Expected exit 2.
```
| Test | Expected |
|---|---|
| T06-01 valid feature/bugfix/hotfix | pass |
| T06-02 invalid branch, wrong ticket/destination | deny |
| T06-03 stale base, invalid earlier commit, merge commit | deny |
| T06-04 direct main push | denied in offline bare-server demonstration |
| T06-05 unreviewed/failing PR merge | remote enforcement test pending |
| T06-06 new commits reset approvals | remote pending |

From root run python3 scripts/demo_module02.py --out evidence/my-module02-demo using fresh output folder. Its maintainer ref advance is explicit offline simulation, never use it against real repositories. Real separate tester: create harmless disposable change, verify direct main push rejected, wrong ticket pipeline fails, missing review and unresolved task block merge if entitled, edit invalidates approval, valid reviewed merge succeeds. Stop if protection fails. Evidence in evidence/module02. Use external checklist for live logs/screenshots.

## Troubleshooting, security
Missing PR SHA: full clone, inspect BITBUCKET_COMMIT and BITBUCKET_PR_DESTINATION_COMMIT on real PR trigger; never override with fabricated hashes. Source stale: rebase/recreate and rerun check. Passing build yet unapproved merge permitted: check Premium and enforcement, reviewer rules and project overlap. Pipeline unavailable: check enablement and minutes. No OIDC, IAM or deploy credentials in PR pipeline; fork/untrusted input must not receive secrets.

## Acceptance criteria / Definition of Done
Local gates pass genuine commit tests, negative cases fail closed; review branch policy, preserve hotfix control and record proof. Real DoD requires actual protected main, reviewer and merge denial evidence, not a local script alone. Local $0 AWS; check Bitbucket plan before spending. Cleanup disposable branches after merge, retain release history. Interview: local scripts can be bypassed, so independent review and server-side enforcement are essential.
