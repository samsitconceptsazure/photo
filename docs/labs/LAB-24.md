# LAB 24 — Dependency-Aware GitOps Deployment
**Module 06 • INF-24 • EP-06/US-024/TASK-024**

Argo runs phases before waves; Sync-wave resources cannot satisfy PreSync dependencies. Platform pre-provisions namespaces, hook service accounts, restrictive hook network policies, DNS and ECR pull before Application. Keep bootstrap outside app-managed resources.

| Phase | Wave | Purpose |
|---|---:|---|
| Bootstrap | external | Namespace, hook SA, prerequisite isolation |
| PreSync | -1 | Signed backend image metadata check; no DB access |
| Sync | -2 | App SAs, ConfigMaps, Services and NetworkPolicies |
| Sync | 0 | Backend Deployment; wait for readiness |
| Sync | 1 | Frontend Deployment; wait for readiness |
| Sync | 2 | HPA and PDB |
| PostSync | 10 | Same signed backend image runs UI readiness, forwarding, release and synthetic dashboard smoke |

Jobs use immutable backend digest, UID/GID 10001, readonly root, no token, no privilege escalation, bounded resource limits, restartPolicy Never, active deadline 180s, backoffLimit 0. Named hooks deleted before next attempt or on success; failed Jobs remain. Capture operation/events; successful logs may be ephemeral. PostSync failure may follow rollout: stop promotion, assess recovery. Full sync mandatory (selective sync skips hooks).

## Database migration boundary
No DB migration tool/schema/credentials yet; PreSync checks actual image metadata (APP_VERSION, GIT_COMMIT, BUILD_NUMBER), not a successful DB migration. See argocd/examples/MIGRATION-PREREQUISITES.md for future design. LAB29 adds actual migration after scoped role, backup, lock, compatibility and recovery review. Never use RDS master secret in app hook.

## Console/CLI
Check bootstrap permissions and CNI/DNS network policy live; after approval conduct full DEV sync. Argo Application Details > Resource Tree > Sync operation details: inspect phase/waves, Jobs, readiness and final operation.
    kubectl --context "$CTX" -n api-dev get sa studio-analytics-hooks
    kubectl --context "$CTX" -n ui-dev get sa studio-analytics-hooks
    kubectl --context "$CTX" -n api-dev get networkpolicy studio-hook-egress
    kubectl --context "$CTX" -n ui-dev get networkpolicy studio-hook-egress,studio-ui-from-hook
    argocd app get studio-analytics-dev --hard-refresh
    argocd app wait studio-analytics-dev --sync --health --operation --timeout 600
    kubectl --context "$CTX" -n api-dev get jobs,pods
    kubectl --context "$CTX" -n ui-dev get jobs,pods
    # If failed hook retained:
    kubectl --context "$CTX" -n api-dev logs job/studio-analytics-preflight
    kubectl --context "$CTX" -n ui-dev logs job/studio-analytics-smoke

Missing succeeded Job expected under delete policy; verify operation phase. Live negative drill only with separately approved disposable sandbox CMP bundle and nonprod release (PreSync deliberately exit nonzero; compare previous Deployment revisions before/after). Never break real production or bypass signature. Local test actually executes PreSync metadata positive/negative and PostSync synthetic HTTP positive/negative.

## Acceptance and DoD
Render ordering, private Services, dedicated SA, exact digest, bounded Jobs and no extra image; failing PreSync prevents rollout, failing PostSync blocks promotion and requires recovery assessment. Actual live hook/job and readiness evidence and rollback decision required. DB migration and DB rollback proof LAB29.
