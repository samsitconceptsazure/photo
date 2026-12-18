# LAB 22 — GitOps Reconciliation Lifecycle
**Module 06 • INF-22 • EP-06/US-022/TASK-022**

Sync status compares desired/live (Synced/OutOfSync/Unknown); health separate (Healthy, Progressing, Degraded, Missing, Unknown). An app can be Synced and Degraded. DEV automated sync and selfHeal true; auto prune false, allowEmpty false. QA/PROD manual. HPA-owned replicas ignored and RespectIgnoreDifferences enabled. Pruning can delete resources; only reviewed explicit full-sync prune after ownership review. Old hashed ConfigMaps need safe cleanup after no pod/rollback references them.

## Local exercise
Run the root signed CMP demo from README; actual desired render is compared against synthetic live deployment, metadata annotation changed, DRIFT reported, restored and MATCH reported. This is not an actual Argo reconciliation. Compare a real redacted live snapshot separately:

    python3 scripts/drift_compare.py --desired /tmp/desired.yaml --live /tmp/live-deploy.json --env dev --role ui

Comparison covers selected fields only; Argo diff authoritative.
 
## Authorized live exercise CLI
After LAB21/23 real DEV and full sync, platform/SRE approves one annotation-only drill on owned DEV resource:

    argocd app get studio-analytics-dev --hard-refresh
    argocd app diff studio-analytics-dev
    kubectl --context "$CTX" -n ui-dev get deploy studio-analytics-ui -o json > /tmp/live-deploy.json
    argocd app manifests studio-analytics-dev > /tmp/desired.yaml
    kubectl --context "$CTX" -n ui-dev annotate deploy studio-analytics-ui studio-analytics/release-version=drift-drill --overwrite
    argocd app get studio-analytics-dev --refresh
    argocd app wait studio-analytics-dev --sync --health --operation --timeout 180
    kubectl --context "$CTX" -n ui-dev get deploy studio-analytics-ui -o jsonpath='{.metadata.annotations.studio-analytics/release-version}'
    argocd app history studio-analytics-dev

Observe before/after, controller events; self-heal may be too fast to capture OutOfSync. No image/security/secret/service tamper. If fails, investigate comparison errors, CMP logs, controller logs, events, evidence, permissions; approved operator restores via full sync after checking desired state. No arbitrary kubectl override or HPA replica drift drill.
Console: Argo Application > Details, Diff, resource tree, history and events; inspect annotation, status and operation success. QA/PROD changes should not auto-heal. No prune deletion exercise on real workloads; only disposable reviewed training resource, explicit deletion approval. No force, replace, selective sync or skip-health.

## Acceptance and DoD
Local selected drift comparison positive/negative passed. Live DEV annotation restored, same image, HPA ownership respected; failed generation never syncs empty output; unauthorized override/sync/prune denied by actual access/governance checks. Record observation and timing; not confirmed in delivered evidence.
