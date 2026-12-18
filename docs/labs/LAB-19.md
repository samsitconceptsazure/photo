# LAB 19 — Kubernetes Reliability, Health Checks and Autoscaling
**Module 05 • INF-19 • EP-05/US-019/TASK-019**

## Configuration
Both workloads: startup /health/startup (5s, 24 attempts; nominal 120s startup budget), liveness /health/live (10s), readiness /health/ready (5s). UI readiness deliberately local to avoid cascading failure; /health/dependencies is separate smoke; API readiness synthetic (no DB yet). Kubelet HTTP probes are not client traffic tests. Deployment RollingUpdate maxSurge 1, maxUnavailable 0, minReadySeconds 10, progressDeadlineSeconds 600, revision history 5; termination grace 45s (API Uvicorn graceful shutdown configured 20s). Explicit SIGTERM/drain and ALB deregistration tests required. Topology spread by zone and hostname ScheduleAnyway (best effort, not availability guarantee). Nodes must be linux/amd64 for locked image architecture.
 
| Environment | HPA min/max per workload | CPU request/limit | Memory request/limit | PDB minAvailable |
|---|---:|---|---|---:|
| DEV proposed | 1/3 | 100m/500m | 128Mi/384Mi | 0 |
| QA proposed | 2/4 | 150m/750m | 192Mi/512Mi | 1 |
| PROD review-only | 2/6 | 250m/1000m | 256Mi/768Mi | 1 |

CPU target 65% of request, metrics-server required; HPA owns desired replicas so no Deployment spec.replicas. First create may default to one pod before HPA converges. PDB controls voluntary evictions, not crashes, direct deletion or guaranteed rollout capacity. DEV PDB=0 explicitly permits voluntary single-replica disruption; QA/PROD min1 proposed, not SLA. Confirm resource sizing/load, node scale, CPU throttling and OOM behavior. No guarantee of zero downtime.

## Live reliability exercise — DEV only approved
```bash
kubectl --context "$CTX" -n ui-dev get deploy,po,hpa,pdb
kubectl --context "$CTX" -n api-dev get deploy,po,hpa,pdb
kubectl --context "$CTX" -n ui-dev describe hpa studio-analytics-ui
kubectl --context "$CTX" -n ui-dev top pods
kubectl --context "$CTX" get nodes -L topology.kubernetes.io/zone
```
Expect CPU metrics present; HPA can remain at min under low load. If metrics unknown, check APIService, resource requests and metrics-server availability with platform team (do not install into shared cluster). Observe HPA time series with `kubectl get hpa -w` in separate shell. In authorized DEV only, generate bounded low-volume test traffic via loopback UI (e.g. 2 concurrent curls per second for 60s, stop on error), record request count, actual latency/errors, CPU, replica count. Increase gradually only within agreed limits; no promise HPA scales. Use `kubectl top`/events, record if threshold not reached. HPA cannot add nodes and requests capacity before new pods become Ready.

### Replacement test
Use an approved DEV disposable workload with no real users. Save pod name and readiness, watch `kubectl --context "$CTX" -n ui-dev get pods -w`; delete one selected DEV UI pod with `kubectl --context "$CTX" -n ui-dev delete pod "$APPROVED_DEV_POD"` only after review. Controller replaces; compare new UID, image, readiness, events and smoke result. A single replica can cause interruption. Do not delete production pods or manipulate externally owned workloads.

### Rolling deployment test
Require next actual signed release; promote only DEV lock, re-render, compare exact pair then reviewed DEV apply per LAB17. Watch rollout status, replicas and ready endpoints; collect non-destructive smoke samples throughout with timestamps (measure availability, do not infer zero downtime). If progress deadline fails or health/metrics degrade, stop promotion, inspect events/logs and previous approved digest lock. Roll back via Git lock and previous signed evidence (LAB16), not uncontrolled kubectl rollout undo that would diverge desired state. Database migration data not restored by application rollback.
 
### Probe failure
In a separate temporary sandbox test copy or isolated fixture, alter probe path to a nonexistent route; static validator rejects it. Only with platform approval test a dedicated disposable workload probe failure (not modifying application release). Observe readiness exclusion / restart / recovery; never inject production health failures.

## Acceptance criteria / DoD
Schema and policy checks show required probes, rolling update, CPU/memory resources, HPA/PDB and topology. Negative tests block missing probe/pin replicas/PDB mismatch. Live DoD needs measured readiness, pod replacement, HPA observed under controlled load, termination and rollout behavior and rollback rehearsal. Document actual limits and if scaling did not occur.
