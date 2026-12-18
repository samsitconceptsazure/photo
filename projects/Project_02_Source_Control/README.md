# Project 02 — Repository and Source Control
**Labs 05–08 | Estimated 1–2 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
Three independent local Git repositories; PR and immutable release metadata. Complete Project 01 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/cicd.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 02 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 02
   ```
4. Initialize the three existing folders only if not already independent Git repositories. Run the disposable local bare-repo exercise for protected main, branch changes, release tags and rejected updates. The app, GitOps and infra repositories are never pushed by the runner.
5. Review private .guided-state/M02/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-05 — Bitbucket Repository Organization](../../docs/labs/LAB-05.md) | Create separate app, GitOps and infra repos | Initialize separate repositories; audit fixture; configure hosted settings manually | Repo settings and commit hashes |
| [LAB-06 — Git Branching and Pull Request Governance](../../docs/labs/LAB-06.md) | Protected main and peer review | Validate Jira branch, commit, ancestry and PR; simulate direct-main rejection | PR and branch rules evidence |
| [LAB-07 — End-to-End Release Traceability](../../docs/labs/LAB-07.md) | Tie Jira issue to deployed image and revision | Validate annotated SemVer tag; generate two digest records and release.env | Sanitized release record |
| [LAB-08 — GitOps Repository and Configuration Governance](../../docs/labs/LAB-08.md) | Git desired state and drift handling | Promote exact pair DEV to QA to PROD simulation; historical rollback; reject invalid change | Git diff/review and revert |

## AWS / service console procedure
Bitbucket > workspace > create or reuse three PRIVATE repositories with original names. Review Repository settings > branch restrictions, default reviewers, merge checks and deployment settings. Require PR and reviewer, prohibit direct main updates, protect release tags where supported; confirm plan entitlement. Compare repository owner and existing origin before adding.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
python3 scripts/bootstrap_repositories.py
python3 scripts/bootstrap_repositories.py --apply
# Optional, reviewed origin configuration only (never overwrite):
python3 scripts/bootstrap_repositories.py --workspace "$APPROVED_WORKSPACE" --apply
git -C samsitconcepts-studio-analytics status
git -C samsitconcepts-studio-analytics-gitops remote -v
git -C samsitconcepts-studio-analytics-infra status
# Follow docs/module02/BITBUCKET-SETUP.md for actual commits/PRs.
```

## Positive and negative validation
- **Positive:** Local independent repositories preserved; feature branch and approved fixture release produce traceable metadata; GitOps PR policy allows correct digest update.
- **Negative:** Fixture direct-main change, forbidden branch, invalid release tag or mismatched origin rejected; do not weaken protections to make a test pass.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Three private hosted repositories verified externally, actual protected settings, positive and rejected PR evidence; source/commit/build/digest traceability. Local demo is fictional hosted governance.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Local $0; confirm Bitbucket seat, build minutes and merge-check plan entitlement before hosted setup. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Retain three repos and commit history. Delete only disposable fixture directories if no longer needed; do not delete real repositories or reset branches. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-05: Hosted private repos and origin/ownership mapping.
- [ ] LAB-06: Actual protected branch, PR, merge and denial evidence.
- [ ] LAB-07: Approved version/metadata/digest traceability.
- [ ] LAB-08: Protected GitOps repo/configuration review.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
