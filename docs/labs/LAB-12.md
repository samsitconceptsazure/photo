# LAB 12 — Secure container software supply chain
**Module 04 / INF-12 / EP-04 / US-012 / TASK-012**  
Objective: one approved Git commit, two independently built images, traceable scanned and signed digests. Existing LAB09–11 Dockerfiles, locked dependencies, private backend and ECR lifecycle are unchanged. All cloud execution is sandbox only.

## Prerequisites and trust decisions
Complete LAB05–11. Dedicated Linux x86_64 runner, Python 3.12, Node 22, Docker Engine/Compose, AWS CLI v2, Git, Trivy (vulnerability DB and language DB access), Syft, Cosign, Gitleaks, Semgrep. Pin independently approved versions and verify official checksums; see `docs/module04/TOOLCHAIN.md`. Pin official Node/Python base manifest digests from the security team's approved registry. No mutable base tags in publication.
A dedicated asymmetric AWS KMS signing key (ECC_NIST_P256 SIGN_VERIFY) and public-key fingerprint must be approved. It is not the ECR encryption key. Keep signer role separate from Terraform admin and runtime identities. Cosign keyed signing is used, not keyless or transparency log; do not upload private artifact metadata to external Rekor by default. Require independently retained public trust anchor. Cosign OCI v2 legacy signature tag can be created once on immutable ECR; retry/compatibility must be tested before adoption.
No Kubernetes admission enforcement until later labs; reviewers verify exact digest before promotion.

## Flow and implementation
1. Git full clone, protected main, annotated SemVer tag matches VERSION.
2. Trivy source vulnerability and secret scanning; Gitleaks full history and tracked snapshot; local Semgrep rules.
3. Docker build exact archived Git source independently. Smoke both containers, verify runtime version.
4. Save exact local images to a private temporary archive. Trivy image scans before push; HIGH, CRITICAL, UNKNOWN and any secret block. Syft CycloneDX SBOM per component; persist hashes and local image IDs (not an SLSA attestation). No secrets or raw scanner findings in artifacts.
5. Publish version tag once to existing dedicated immutable ECR; compare push digest against ECR result, await completed BASIC scans (HIGH/CRITICAL block with no exceptions).
6. Sign each `repository@sha256:...` with Cosign; verify against pinned public key. Sign canonical evidence envelope binding schema-v1 release record, both digests, SBOMs, scan and smoke hashes.
7. Only after every gate succeeds create release.json and release.env; verify and propose DEV lock in LAB14. Never push manifests to EKS.

## AWS console
Switch to approved sandbox account, us-east-1. ECR > Repositories > select dedicated frontend/backend > verify tag immutability, encryption, lifecycle and scan-on-push (registry settings; do not change shared settings). After release, open Images > version tag > verify digest and scan results. Review signature OCI artifact/tag alongside image; do not delete signature or tagged rollback releases.
KMS > Customer managed keys > Create key > Asymmetric > Sign and verify > ECC_NIST_P256 > dedicated alias and owner tags; explicitly review administrators and key users. Enable IAM delegation/key policy for only approved role; do not make key public. This creates a billable key; confirm cost before create. An existing approved asymmetric key is preferred.
Signing role only needs kms:Sign, kms:GetPublicKey and kms:DescribeKey on key ARN, no key admin.
Download public key using administrator-approved role and pin fingerprint via separate security channel.
```bash
export AWS_PROFILE=studio-analytics-sandbox AWS_REGION=us-east-1
aws sts get-caller-identity
aws kms describe-key --key-id "$CI_SIGNING_KEY_ARN" --query 'KeyMetadata.{Spec:KeySpec,Usage:KeyUsage,State:KeyState}'
cosign public-key --key "awskms:///$CI_SIGNING_KEY_ARN" > trust-public.pem
sha256sum trust-public.pem
```
Public key SHA256 is non-secret, but integrity critical. Never copy a hash from the same untrusted release artifact as the trust anchor.

## CLI
From fresh, protected app repository clone (not ZIP folder; bootstrap LAB05):
```bash
python3 scripts/security_gate.py source --out /tmp/sia-source-gates
# Create fresh evidence directory outside checkout; plan first.
python3 scripts/publish_release.py --tag "$RELEASE_TAG" --issue "$RELEASE_ISSUE" \
 --pr "$RELEASE_PR" --build "$RELEASE_BUILD" --source-repository "$SOURCE_REPOSITORY" \
 --account "$CI_ACCOUNT" --profile "$AWS_PROFILE" --prefix "$CI_PREFIX" \
 --node-base "$NODE_BASE" --python-base "$PYTHON_BASE" --output /tmp/sia-release \
 --secure --signing-key-arn "$CI_SIGNING_KEY_ARN" --public-key-sha256 "$CI_PUBLIC_KEY_SHA256"
# After plan and approval add --execute --confirm-sandbox "$CI_ACCOUNT" with unused output path.
python3 scripts/security_gate.py verify --out /tmp/sia-release --public-key-sha256 "$CI_PUBLIC_KEY_SHA256"
# Independent reviewer: authenticate to the approved ECR with temporary read-only credentials;
# verify each exact URI from release.json, never a tag.
cosign verify --key trust-public.pem --insecure-ignore-tlog=true "$IMAGE_DIGEST_REF"
```
A partial publish is not an approved release: immutable image/tag may exist despite failed scanning/signing. Quarantine via release record policy; no forced overwrite/delete. Inspect sanitized ECR results, fix in new reviewed source commit and increment release version. Keep signature, SBOM and associated signed evidence in approved restricted artifact store beyond pipeline retention. The exercise does not prove byte-for-byte reproducible builds; pins and archive constrain inputs, repeatability requires separate testing.

## Positive and negative exercises
| Scenario | Action | Expected |
|---|---|---|
| Approved source | Run full source gate in clean clone | Sanitized PASS summary |
| Synthetic secret | Generate fake patterned value in disposable file, scanner only | Gitleaks blocks; redacted |
| Image with unapproved HIGH | Supply report fixture or isolated intentionally vulnerable disposable image | No release metadata |
| Critical with exception | Based on fixtures in tests | Block regardless of exception |
| Invalid signature | Change signed training envelope bytes | Cosign verify fails |
| Different trusted key | Supply different public-key SHA256 | Verification blocked |
| SBOM/digest tamper | Alter signed report hash or release pair | Block DEV proposal |
| ECR tag reuse | Retry same version | M03 immutable preflight blocks |
| Scanner unavailable | Remove scanner from disposable runner PATH | Gate blocks; no release record |
| Secret-bearing build context | Add harmless synthetic secret to tracked snapshot | Gate blocks before build/push |
Actual execution log and synthetic tests separated in `evidence/module04`; no registry/customer actions were performed by ChatGPT.

## Acceptance criteria and DoD
- Two builds, scans and nonempty SBOMs verified; exact registry digests recorded without mutable deployment tags.
- Both OCI signatures and detached evidence signature verify against independently pinned public key.
- All negative cases blocked; no real secrets in artifact or logging; designated security reviewer accepts evidence.
- Retention and recovery reviewed; live pipeline sign-off remains pending until sandbox execution.
- Clean local temp directories, retain only sanitized evidence. KMS key deletion needs approval and invalidates future KMS signing; preserve public key for historical verification. Do not delete shared or in-use ECR resources.
