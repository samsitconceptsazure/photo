# LAB 23 — Controlled Multi-Environment Promotion
**Module 06 • INF-23 • EP-06/US-023/TASK-023**

1. Retain real M04 signed envelope, SBOM, scan evidence, independently verified registry signatures. ECR console > repositories > images: match actual digest and retention; verify with Cosign and approved key. Custodian reviews evidence and actual image. Git never stores secrets or private keys.
2. DEV PR changes only overlays/dev/release-lock.json with exact envelope hash; protected main and checks. Merge approved PR with evidence mounted and DEV enabled. Controller auto-sync; inspect full sync, PreSync, readiness, PostSync and operation success. Compare runtime image IDs to approved platform digest. Stop on failure.
3. QA: from latest main copy exact DEV record via promote.sh. Require actual DEV smoke/integration evidence, security gate and change approval. Generate PENDING approval draft; independent custodian checks exact lock/config hash, actual evidence and authorized QA/release reviewers. Merge reviewed protected PR; publish trusted record, manually sync QA after comparison. If QA fails, block production.
4. PROD means isolated production simulation, never customer prod. Approved sandbox account/cluster and separate ui/api namespaces. Enable explicitly after QA. Require QA regression, security/technical lead/database/SRE/release readiness, ticket, window, recovery compatibility. Same digest pair and manual full sync. Record actor/revision, operation phase, test evidence, runtime IDs, decision. Approval JSON fields are trusted custodian attestations, not cryptographic reviewer signatures.

## CLI workflow
    git pull --ff-only
    git switch -c promotion/SIA-23-promote-qa
    bash scripts/promote.sh --env qa --evidence "EVIDENCE:$QA_RECORD_ID"
    git diff -- overlays/qa/release-lock.json
    python3 scripts/approval_draft.py --repo . --trusted "$TRUSTED_CONTEXT/gitops" --env qa --ticket "$QA_TICKET" --out /tmp/qa-approval-pending.json
    # Commit only lock and open PR; approve with independent actual evidence.
    # After authorized merge and custodian approval:
    argocd app get studio-analytics-qa --hard-refresh
    argocd app diff studio-analytics-qa
    argocd app sync studio-analytics-qa
    argocd app wait studio-analytics-qa --sync --health --operation --timeout 300

Repeat for prod after QA, upstream_validation=QA_REGRESSION_PASS. Console: Bitbucket PR Files changed/check/reviews; Argo project and application Details > Diff > Sync (full, no prune/force/selective sync). Release operator must follow approved manual window; optional Sync Windows via separately reviewed project change. Sync RBAC alone does not enforce full sync or safe options. Review exact revision and refreshed manifests. Approval revocation requires disabling sync/reviewing cache and stopping ongoing operation; files are not real-time admission control.

## Rollback
Stop progression. Identify previous approved same-environment Git ancestor, retained signed images and schema compatibility. Rollback branch:
    bash scripts/rollback.sh --env qa --previous "$HISTORICAL_GIT_SHA" --evidence "EVIDENCE:$RECOVERY_RECORD_ID"

Review lock-only PR, independent recovery approval (upstream_validation=RECOVERY_REVIEW, including DEV rollback), merge, refresh controller and sync. Retain signed original pair; never use a history rollback that diverges from Git or restores data implicitly.

## Acceptance and DoD
Local exact digests, real Cosign fixture, missing/wrong QA/PROD approval rejected; earlier regression covers Git promotion and history. Live ECR publication/signature, DEV smoke and QA regression, actual hosted protections, manual approved release, negative tests and captured operation history required. No real test pass or actual approval inferred from fixture.
