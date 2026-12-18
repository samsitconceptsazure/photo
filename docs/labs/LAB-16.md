# LAB 16 — Immutable Artifact Promotion Strategy
**Module 05 • INF-16 • EP-05/US-016/TASK-016**

## Objective
Build UI/API once in LAB11–15, promote the same pair of repository-qualified SHA-256 digests through DEV → QA → PROD without rebuilding or copying environment-specific secrets into images. The schema-v1 release lock remains the authoritative image record; Kustomize images are derived in a temporary staging tree. DEV/QA are proposed, PROD configuration is review-only here.

## Inputs and implementation
- Module 04 signed evidence directory, independently approved public key SHA256, approved ECR repositories, release.json and release.env.
- Existing app Git commit SHA, Jira issue and PR/build references, Cosign, SBOM and scan evidence.
- GitOps: existing `scripts/promote.sh`, `scripts/rollback.sh`, `scripts/validate_gitops_change.py`; new `scripts/render_overlay.py`, `scripts/validate_render.py`.
- No mutation of Docker image binaries; mutable tags cannot authorize deployment. Repository and digest are both compared. Environment-specific nonsecret configuration is in generated ConfigMaps. Secrets Manager/SSM retrieval and Pod Identity are LAB25–26; deliberately no Kubernetes Secret, AWS keys or endpoints here.

## Local exercise (fictional artifacts only)
From the GitOps repo, install Kustomize and PyYAML as in the module guide. Run:
```bash
python3 -m unittest discover -s tests -p test_module05.py -v
python3 scripts/render_overlay.py --env dev --out /tmp/dev-preview.yaml
python3 scripts/render_overlay.py --env qa --out /tmp/qa-preview.yaml
python3 scripts/render_overlay.py --env prod --out /tmp/prod-preview.yaml
grep 'image:' /tmp/{dev,qa,prod}-preview.yaml
```
The test suite commits exact fixture locks in a disposable Git repository, validates each proposed change and actual Kustomize output, then introduces a new DEV release and reverts to the prior lock. Fictional IDs/digests cannot be pulled. Preview may also render a real candidate lock for review, but is not authorized to apply.

## Actual sandbox release workflow (after M04 gates)
1. Bitbucket Pipelines > completed custom release-sandbox > download signed evidence from approved archive location, verify approver and public key via separate trust channel. Verify both image digests and OCI signatures in ECR, not tags. AWS Console > ECR > Repositories > select each approved repo > Images > compare Image digest with release.json.
2. Read the Module 04 sign/verify logs, SBOM, scan and release metadata. Execute trusted app verifier:
```bash
python3 /path/to/trusted/app/scripts/security_gate.py verify \
  --out /path/to/signed-evidence --public-key-sha256 "$APPROVED_PUBLIC_KEY_SHA256"
```
3. Existing M04 proposal creates a DEV-only PR with EVIDENCE:build-<build>-<first12 of envelope SHA256>. In Bitbucket PR Files changed, confirm only overlays/dev/release-lock.json; protected main and required checks/review. Merge only after signature/digest checks and security approval.
4. Local GitOps main after approval:
```bash
git pull --ff-only
python3 scripts/render_overlay.py --env dev --mode sandbox \
  --account "$SANDBOX_ACCOUNT" --prefix "$ECR_PREFIX" \
  --app-repo /path/to/trusted/app --evidence-dir /path/to/signed-evidence \
  --public-key-sha256 "$APPROVED_PUBLIC_KEY_SHA256" --out /tmp/dev-candidate.yaml
```
The DEV candidate is render-only; follow LAB17 preflight and explicit operator approval.
5. After approved real DEV smoke and test evidence, QA then PROD promotion PRs copy upstream release exactly. From clean approved main, branch using LAB06 issue conventions; run `bash scripts/promote.sh --env qa --evidence EVIDENCE:approved-qa-test-record`. Commit only QA lock, open PR, then merge through approval. PROD uses `--env prod` after QA and release approvals. **Do not deploy QA/PROD in this module.** Review-only renders demonstrate digest preservation and config isolation; real environment provisioning and approvals are separate.
6. Recovery: identify previous approved Git commit and retained image digests. On a rollback branch run `bash scripts/rollback.sh --env dev --previous "$HISTORICAL_GIT_SHA" --evidence EVIDENCE:reviewed-recovery-record`. Review and merge, reverify signed prior evidence and render. Do not rebuild or force push. Database recovery is distinct.

## Positive / negative tests
- Same pair rendered for all three environments after sequential fixture promotions; rollback restores original pair.
- Reject missing lock in sandbox, simulated artifacts, missing/wrong envelope, mismatched account/prefix, mutable tag/digest tampering, QA before DEV and incorrect upstream pair.
- Raw kustomize build fails intentionally; no image placeholder can reach rendered output.
- Live ECR image existence, trust/signature and workload imageID verification require actual sandbox.

## Acceptance criteria and DoD
- Exact pair, immutable reference and provenance annotations match release lock; no digest drift or tag substitution.
- Approval and evidence references remain auditable; lock change PR is isolated.
- Local render, schema, policy and negative tests recorded; real rollout and signed release verified separately.
- No secrets or production changes. Definition of done for live promotion requires reviewer sign-off and environment-specific evidence, not merely successful preview.
