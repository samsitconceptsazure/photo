# Bitbucket Cloud — external configuration checklist
**Requires your authorized private training workspace. No resources were created by this package.**
 
## 1. Create three private repositories
1. Sign in to Bitbucket Cloud using your own account. Select the confirmed sandbox workspace.
2. Create → Repository; select or create a training project (e.g. SIA); create these exact repo slugs individually:
   - samsitconcepts-studio-analytics
   - samsitconcepts-studio-analytics-gitops
   - samsitconcepts-studio-analytics-infra
3. Private access, Git, no auto README, no extra sample commits. Verify each repo has separate URL and no content. If already nonempty, stop and clone/reconcile deliberately; never force-push.
4. In workspace/project/repository settings grant members least privilege on each repository. Developers write only app feature branches; platform proposes GitOps; infrastructure engineers write infra branches; reviewers read/review; Argo future read-only access key, separate from CI.
5. Set up personal SSH key only on your workstation: ssh-keygen -t ed25519 -C "your-label" -f ~/.ssh/studio-bitbucket (choose a unique file, passphrase). Add public key under personal settings → SSH keys. Never upload private key. Check authentic Bitbucket host fingerprints in Atlassian docs before first SSH connection; ssh -T git@bitbucket.org. If custom key isn't selected, add IdentityFile and IdentitiesOnly in local SSH config. No static AWS key is required for M02.

## 2. Bootstrap Git (before locking main)
From extracted root, use python3 scripts/bootstrap_repositories.py --workspace YOUR_WORKSPACE_SLUG for plan, then same command with --apply if correct. It does not contact Bitbucket. For each repo run git status --short, git config user.name, git config user.email; if unset configure locally. Inspect git add --dry-run . and review files for credentials and local state before staging. Initial commit and push only once to empty, approved remote, as sandbox owner. See LAB-05.

## 3. Protect main
Repository → More actions (…) → Settings → Branch restrictions → Add a branch restriction. Choose exact main branch. Block direct writes without PR, block deletion and history rewriting, allow explicit authorized users/groups to merge through PR. Ensure project settings don't introduce conflicting rules. Under merge checks set approval threshold, successful build and no failed/in-progress builds, all tasks resolved, no changes requested, reset approvals when source changes; enable preventing merge with unresolved checks if Premium. Verify actual labels/entitlement in your workspace. Set default reviewers under Pull Requests (repo/project). In Merge strategies allow approved fast-forward; maintain issue-keyed commit subjects when using squash. Disable automatic merge for training.

## 4. Enable policy-only pipeline
Navigate Pipelines and enable it for each private repo (or Settings → Pipelines settings, depending on UI). Review image and build-minutes policy. Each repo contains bitbucket-pipelines.yml using full Git clone and Python standard library tests. No AWS credentials, OIDC or deployment roles needed now. Run a PR against main; inspect actual source SHA, destination SHA and passing/failing result. Do not mistake a passing governance test for application security or release readiness. The source/destination hash variables are supplied by Bitbucket; if absent, fail closed and inspect environment/trigger, not override them.

## 5. Validate cloud enforcement
Use a disposable feature change and separate learner/reviewer identities; test normal feature push succeeds, direct main push fails (use harmless file or empty commit, sandbox only), incorrect issue-key PR fails, missing review and unresolved task blocks merge when entitled, approval reset after source changes, reviewed matching-commit PR succeeds. Do not force push, disable protection, use a company repo, or test destructive removal of important tags. On no Premium plan, confirm advisory result and manually restrict release; do not call enforced gate complete.

Capture redacted repo settings + build log + PR checks + merged revision. Do not capture authentication tokens. Evidence templates in this directory. Bitbucket security/branch settings and approval proof cannot be established by local scripts. A branch-protection config document isn't an applied control.

## References (official)
- https://support.atlassian.com/bitbucket-cloud/docs/create-a-repository/
- https://support.atlassian.com/bitbucket-cloud/docs/set-up-personal-ssh-keys-on-linux/
- https://support.atlassian.com/bitbucket-cloud/docs/pull-request-and-merge-settings/
- https://support.atlassian.com/bitbucket-cloud/docs/suggest-or-require-checks-before-a-merge/
- https://support.atlassian.com/bitbucket-cloud/docs/configure-a-projects-branch-restrictions/
- https://support.atlassian.com/bitbucket-cloud/docs/create-a-pull-request-to-merge-your-change/
- https://support.atlassian.com/bitbucket-cloud/docs/variables-and-secrets/
- https://support.atlassian.com/bitbucket-cloud/kb/pull-request-templates-in-bitbucket-cloud/
- https://support.atlassian.com/bitbucket-cloud/docs/set-up-repository-access-keys-on-linux/
- https://developer.atlassian.com/cloud/bitbucket/rest/api-group-branch-restrictions/
- https://support.atlassian.com/bitbucket-cloud/kb/getting-401-http-error-while-authenticating-to-bitbucket-cloud-rest-apis/

## Optional CLI settings snapshot
From capstone root, first run **offline**:
 
    python3 scripts/audit_bitbucket.py --fixture docs/module02/bitbucket-settings-SIMULATION.json

The fixture deliberately leaves enforcement missing. For live GET only, if the sandbox repository admin approves short-lived API token usage:

    python3 scripts/audit_bitbucket.py --workspace YOUR_WORKSPACE_SLUG

It prompts locally for Atlassian email and scoped API token (no token in shell history or output). Read repo details requires repository read scope; branch-restriction GET requires repository admin scope according to REST docs. That scope is powerful; request only as authorized, use short expiry and revoke after audit. Prefer console evidence if not authorized. The script never POSTs, follows no redirects and restricts authenticated requests to the expected HTTPS API paths. Rules are summarized without identity names. It inspects exact main glob rules; other rules, project restrictions, entitlement and real enforcement remain manual validation.
