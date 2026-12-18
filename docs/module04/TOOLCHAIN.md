# Module 04 — Runner toolchain, configuration and security ownership

## Tools and version policy
Runner images/VM bootstrap are organization-owned. Use disposable Linux amd64 pools described in LAB14, install from approved internal mirror or official signed/checksummed distribution, pin binaries and dependencies, verify signature/checksum independently, patch regularly. The following **reference versions were tested or attempted in this workspace, not a production security endorsement**:
| Tool | Reference | Scope |
|---|---|---|
| Node | 22 | Existing locked frontend |
| Python | 3.12 | Existing hash-locked backend |
| Terraform AWS | 1.12.2 / 6.14.0 | Existing lock reused |
| Gitleaks | 8.28.0 | Actual local |
| Cosign | 2.6.1 | Actual local blob signing; OCI/KMS pending |
| Syft | 1.32.0 | Directory SBOM only |
| Semgrep | 1.143.0 | Local rule CLI; compatible Pydantic 2.11.9 tested |
| Checkov | 3.2.495 | IaC scan |
| Kubeconform | 0.7.0 | Fixture schema |
| Conftest | 0.62.0 / OPA 1.6.0 | Fixture policy |
| Trivy | Approved current compatible release | CLI/database and container runtime required |
| SonarQube/Scanner, ZAP | Organization-approved | Optional integration, no server provisioned |
| AWS CLI v2, Docker Engine/Compose | Organization-approved | Release runtime pending |

Before enabling run `git --version; node --version; python3 --version; docker version; docker compose version; aws --version; gitleaks version; semgrep --version; trivy --version; syft version; cosign version; checkov --version; kubeconform -v; conftest --version`. Record version, checksum and provenance in release evidence. For Trivy require network to approved vulnerability databases and no skip DB update; verify age policy and check actual language-package coverage. Avoid public scan uploads. Download checksums from official release pages; validate detached release signatures and provenance according to security policy. Example: `sha256sum -c approved-checksums.txt` after placing exact files.
Pip-based scanner reference installations used an isolated environment; for production pin transitive scanner wheels/hashes or approved images, not the app dependency lock. No scanner executables included in ZIP. Tool invocation failures block release. The v2 Cosign OCI signature format default uses legacy tag; test immutable repository, first-sign, verify, cleanup/retention, and compatible registry mode before enabling. Do not adopt historical versions without refreshing security review.
 
## Costs (illustrative planning, USD; confirm live pricing)
No cloud resources created here. Incremental LAB12–15 pilot, excluding earlier EKS/ECR/NAT/Databricks etc:
- Bitbucket cloud builds/runner minutes and license: self-hosted validation/scanner/release/proposal hosts consume compute; use existing dedicated isolated capacity or approved short-lived sandbox VM. Estimate 10 runner hours × assumed $0.10/hour = $1; 40 GB-month artifact at assumed $0.10/GB = $4 (only if applicable service/storage). These are **hypothetical unit rates, not vendor quotes**.
- KMS dedicated key: key-month + signing/API requests; budget assumed $1 key-month + $0.03 for a small synthetic practice volume; confirm asymmetric key/API rates and region. Shared existing approved key may avoid new key fee.
- ECR: image/SBOM/signature storage, data transfer, replication; LAB11 costs persist. No enhanced scanning automatically enabled; BASIC mode required by current script. Check actual registry scanning/Inspector charges before enabling enhancements.
- SonarQube server/licensing or ZAP host and artifact retention: external optional, budget separately.
- IAM OIDC/STS role permissions do not create compute; check actual AWS/Bitbucket usage and account policies. Set AWS budget alert, tags and stop idle runners. No promise of free tier.
 
## Cleanup checklist
Disable custom release and GitOps proposal access; revoke/rotate repository access token and runner registration, remove temporary credentials. Review pending DEV PRs and close abandoned ones. Delete only dedicated ephemeral runner hosts/caches after evidence retained. Terraform destroy only explicit module state with plan approval, never reused OIDC provider/key/production infrastructure. KMS deletion requires separate approval and retention of public key. Keep immutable approved ECR digests, signatures, signed envelope, scan/SBOM artifacts and Git history according to release retention. Do not remove rollback images while referenced. Review AWS budgets and charges. Module 03 resources are preserved.
