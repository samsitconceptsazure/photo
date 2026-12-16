# Prerequisite checklist
- Local: Python 3.12, Node.js 22 or validated supported Node range, npm, Git, optional Docker + Compose, enough CPU/RAM/disk for images. Use install/lock instructions; review dependency scan.
- Later: AWS CLI v2 authenticated by approved short-lived session, kubectl compatible with chosen cluster, Helm, Terraform version supporting S3 native lockfiles, Kustomize, Argo CD CLI compatible with server, approved security tool versions. Obtain from official vendor instructions. Run scripts/preflight.sh.
- AWS: isolation + budget, region and account owner, network/domain ownership, EKS supported version, resource quotas, IAM and state approvals, AWS model entitlement, backup policy.
- Bitbucket: workspace, private repos, approval rights, CI build minutes, OIDC provider issuer/aud/sub restrictions and supported merge checks; no static AWS keys.
- Google: separate OAuth application, exact callback, authorized origins, secure session key stored outside Git.
- Databricks: AWS workspace access, SQL warehouse and Unity Catalog where available, OAuth principal/scoped grants and training schema/approved serving endpoint. Free/trial availability is not assumed.
- All secrets/config are configured locally using approved mechanisms, never pasted into chat.
