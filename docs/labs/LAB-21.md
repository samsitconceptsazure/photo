# LAB 21 — Argo CD Continuous Deployment Architecture
**Module 06 • INF-21 • EP-06/US-021/TASK-021**

## Objective and components
Bitbucket produces independent UI/API images, signed release evidence and release-lock PR; protected GitOps main holds desired state. Argo API server exposes status and authorized sync, repo-server fetches read-only Git and delegates rendering to CMP sidecar, application controller compares rendered manifests and Kubernetes live state, AppProject restricts source/destination/group/kind and RBAC, Application selects project/repository/target. Redis/cache supports operation; authentication/group mapping needs approval. Controller identity is separate from Bitbucket OIDC, EKS node pull and workload identity. No direct CI deployment.

## Console and CLI procedure
1. EKS Console > Clusters > dedicated sandbox > Overview/Networking/Access/Resources: verify account, region, node capacity, private networking, access and exclusive ownership. Read LAB17 and runbook. Do not change company cluster.
2. Follow [operator runbook](../module06/OPERATOR-RUNBOOK.md) for approved Argo installation, trusted CMP build/publish, private evidence PVC, read-only repository, group mapping and restricted AppProjects. DEV only initially. Existing M05 manual DEV resources must be evaluated for ownership; never adopt another app's resources or force.
3. Bitbucket > GitOps > Repository settings: provision approved repo-read token or read-only access key. Argo UI Settings > Repositories > Connect Repo (generated bundle uses HTTPS); use exact source URL, verified TLS, approved credential secret handling. No CI kubeconfig or cluster role.
4. Argo UI Settings > Projects > studio-analytics-dev: inspect exact Git URL, sandbox server, ui-dev/api-dev, allowlisted resource kinds and project roles. Application > Details: source main, plugin studio-lock-v1, health and sync status, resource tree, events and history. Check real group mapping and sign-in.
5. Check actual controller permissions separately. AppProject is not Kubernetes RBAC; stock controller may have broad RBAC. Dedicated instance and owner review of controller access, namespace-scoped cluster registration or scoped Roles are mandatory; no shared production installation.

    argocd app list
    argocd app get studio-analytics-dev --hard-refresh
    argocd app manifests studio-analytics-dev
    argocd app history studio-analytics-dev

Null lock produces render error, not empty successful desired state. Compare exact image reference and release metadata after actual approved artifact present. Never print Git credentials.

## Tests, acceptance and DoD
Positive: exact project source and namespaces, plugin name, read-only evidence and non-root UID 999, approved registry and verified signed input generates YAML. Local CRD and built-in schema check fixtures passed. Negative: uninitialized lock, arbitrary app identifier, mismatched config/account, tampered evidence, missing approval and unexpected kinds blocked. Hosted observer must not sync/update; release operator must not override or set; API server denies unrelated repo/destination. Live DoD: approved sandbox, CMP image built/scanned/signed and pinned, Git connection and SSO/group review, reconciled resources and runtime health, positive/negative actual checks and redacted logs. No live deployment performed here.
