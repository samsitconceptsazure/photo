# Module 02 — approved target branch and review policy (proposed)
 
| Repository | Writer | Independent reviewer(s) | Main merge authority | Automation identity |
|---|---|---|---|---|
| Application | Developers, scoped feature branches | 1 minimum, designated technical peer | Maintainer/release group through PR only | CI validates; later pushes ECR by OIDC |
| GitOps | Platform or authorized proposer, proposal branches | 2 minimum across repository, including release/QA/security role as appropriate | Release managers through PR only; no machine merges to main | Argo CD read-only Git; CI proposes PR only in later labs |
| Infrastructure | Cloud/platform engineers on feature branches | 2 minimum, cloud owner and security | Infrastructure owner through PR only | separate Terraform role; no apply yet |

Enforce stronger repository-wide GitOps controls because branch restrictions are not path-specific. Protected main: no direct pushes (empty allowlist), no force-push/history rewrite, no deletion, restrict merges to human-approved maintainer groups, no automatic merge. Minimum successful builds 1 on latest commit with no failed/in-progress builds; require all tasks resolved, no changes requested, fresh approvals after source change. Premium supports blocking unresolved merge checks. Without enforced merge checks, label these checks advisory; restrict merger group and use manual evidence review (not equivalent to server blocking). Do not approve cloud deployment until enforced protection is demonstrated. Confirm project-level overlapping settings too.

Branches: feature/SIA-123-add-report, bugfix/SIA-124-fix-query, hotfix/SIA-125-restore-health, chore/SIA-126-docs, promotion/SIA-127-dev-001, rollback/SIA-128-prod-001. SIA is an illustrative Jira project key; replace with real key in your sandbox. All new non-merge source commits have subjects like SIA-123: add report. Main only; no permanent DEV/QA/PROD branches. Environment changes live in paths. Avoid merge commits in PR branches; rebase on latest origin/main and request fresh review. Choose fast-forward only where practical (keeps the exact source commits); squash also possible with approved issue-keyed squash title. Source policy runs on source SHA, not temporary test merge.

Hotfix: open issue, branch from current main, minimal change, run same mandatory checks and independent review, merge, tag approved patch, promote via same GitOps process. Expedite review, not bypass it.

Tag protection: only release managers create annotated tags on main. Never move/reuse/delete a published release tag. Local simulation hook rejects tag deletion/update. Bitbucket Cloud branch restrictions are not assumed to enforce tag immutability; verify available controls and role permissions, review tag activity, use immutable ECR references and registry retention. No hosted tag protection is claimed.

The PR script validates content and ancestry; it cannot authenticate reviewers, verify Jira or verify the effective remote permissions. The versioned pipeline and script are themselves modifiable in PRs; designated platform/security reviewers must review any governance changes, and server-side independent enforcement remains necessary. The local demo uses a disposable bare Git server only, not Bitbucket access control.
