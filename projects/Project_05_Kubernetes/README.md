# Project 05 — Kubernetes Deployment and Configuration Management
**Labs 16–20 | Estimated 3–4 h with prerequisites ready.** Actual hosted provisioning and approvals may extend this estimate.

## Goal and entry gate
Same digest pair across environment overlays; private backend and readiness. Complete Project 04 local checkpoint. For actual sandbox progression, complete its external acceptance and retain resource ownership/IDs privately.
Use the original three repository directories. Keep all existing files and resources; do not create new repositories per project. The final baseline contains all modules; the guided sequence activates/exercises capabilities cumulatively, not historical source branches. Local execution never performs cloud change, hosted Git push or Argo sync.

## Architecture
![Proposed architecture](../../docs/diagrams/m05-kubernetes.png)
![Proposed architecture](../../docs/diagrams/m05-promotion.png)

## Continuous hands-on session
1. Read the embedded lab checklist below and confirm access/ownership. See [master guide](../../GUIDED-IMPLEMENTATION.md).
2. From capstone root, plan:
   ```bash
   ./run-module.sh 05 --plan
   ```
3. Run the whole local sequence in one command:
   ```bash
   ./run-module.sh 05
   ```
4. Render all three reusable base overlays using the same fictional immutable pair, validate schema and policies, then exercise signed fixture tamper rejection. Inspect workload placement, private API, readiness, HPA, PDB, service accounts and environment isolation.
5. Review private .guided-state/M05/<run-id>/ logs, fixture files, lab-review.json and checkpoint.json. The six numbered scripts run individual stages and reject out-of-order use. They may be called from any directory; extra options are passed through. A failure stops further stages; rerun same command to resume.
6. Complete the sandbox console and CLI procedure below with approved access, using the exact linked original lab for detailed steps, safety checks, negative tests and cleanup. The runner deliberately does not execute these cloud/hosted operations. External check is not implied by a green local checkpoint.
7. Record approved external evidence references using external-review.example.json (copy outside Git), then record the learner/reviewer declaration. Chain to next module only after appropriate live acceptance. The declaration is not independent proof or permission to deploy.

## Embedded labs — one exercise, no reinitialization
| Lab | Business scenario | Implementation and test | Required evidence |
|---|---|---|---|
| [LAB-16 — Immutable Artifact Promotion Strategy](../../docs/labs/LAB-16.md) | Promote same frontend/backend digest | LAB-16.md; exact digest and signed envelope; local promotion/rollback; hosted approval pending | Git diffs and runtime digests |
| [LAB-17 — Kubernetes Application Deployment](../../docs/labs/LAB-17.md) | Deploy UI publicly, backend privately | LAB-17.md; review sandbox ownership; render and validate; approved DEV dry run | Pod, service and ingress evidence |
| [LAB-18 — Secure Application Networking](../../docs/labs/LAB-18.md) | Server-side API forwarding; no public API | LAB-18.md; DNS + same-environment UI-to-API; negative access tests | Connectivity and denied-path tests |
| [LAB-19 — EKS Reliability and Self-Healing](../../docs/labs/LAB-19.md) | Replace failed pods; keep ready replicas | LAB-19.md; inspect probes and resources; run controlled failure, scaling, rollout tests | Events, readiness, measured capacity |
| [LAB-20 — Kustomize Configuration Management](../../docs/labs/LAB-20.md) | Reuse base with independent env values | LAB-20.md; build three overlays; review isolation and exact digests; test CI | Rendered manifest validation |

## AWS / service console procedure
AWS EKS > dedicated sandbox cluster > Overview/Networking/Access/Add-ons/Resources. Confirm private workers, node-pull IAM, CNI/NetworkPolicy support, metrics API, CoreDNS and ownership tags. EC2 > target groups and ALB: inspect only if approved; no public ingress in unauthenticated baseline. Use proposed QA/PROD overlays for review, DEV-only approved manual sandbox exercise before Argo.

## CLI procedure
Run the main local command above. Commands below are a separate operator workflow, not a batch script to run blindly. Set placeholders to independently authorized sandbox values. Inspect actual resource ownership before applying any change. Follow the linked original runbooks for all writes; never deploy preview/fictional artifacts.

```bash
# See LAB17 for dedicated fresh kubeconfig and scope checks:
python3 samsitconcepts-studio-analytics-infra/scripts/verify_eks_sandbox.py --profile "$AWS_PROFILE" --account "$SANDBOX_ACCOUNT" --cluster "$SANDBOX_CLUSTER" --context "$CTX"
kubectl --context "$CTX" get nodes
kubectl --context "$CTX" -n ui-dev get deploy,svc,pods,hpa
kubectl --context "$CTX" -n api-dev get deploy,svc,pods,hpa
# Preview using original guard (never apply preview):
(cd samsitconcepts-studio-analytics-gitops && bash security/check_overlays.sh)
```

## Positive and negative validation
- **Positive:** Three valid rendered environments; identical digests; only ClusterIP API; readiness/HPA policies and resource allocation verified.
- **Negative:** Invalid public backend, wrong namespace, mutable image, missing policy or tampered signature must reject. Production and preview manifests must never be applied.
- **Troubleshooting:** Inspect the failed stage log, verify tool and dependency versions, review [fault roadmap](../../docs/FAULT-ROADMAP.csv) and [troubleshooting guide](../../docs/TROUBLESHOOTING.md). Fix prerequisites without disabling gates; retry same command. Use --restart if reviewed source changed or an earlier checkpoint was replaced.

## Acceptance criteria
Kustomize schema and policy validation plus actual sandbox namespace, HPA/probe/network enforcement evidence; real EKS/edge validation requires ownership and secure authentication.

## Definition of Done
- All six local stages passed, checkpoint and hashed evidence retained; no unknown local failure.
- Every embedded lab reviewed against its original acceptance criteria and Definition of Done.
- External validation results recorded by responsible owners with redacted actual evidence, or explicitly pending; no local/simulation result relabeled as live.
- Reviewed changes, release evidence, cost and remediation/rollback decisions documented.
- Carry resources and code forward without reinitializing or resetting existing repositories.

## Cost estimate and cleanup
Local $0 AWS; EKS control-plane hours, node EC2/EBS, NAT/endpoints, ALB only when approved; share dedicated sandbox for subsequent modules. See module05 cost guide. Estimates are planning only; confirm current pricing and capacity with your approved account and [master cost document](../../docs/COST-ESTIMATION.md).

Retain dedicated cluster, namespaces and verified artifacts for Project 06. Do not delete shared VPC/cluster/ALB or modify existing production resources. The cleanup stage is non-destructive: it retains shared dependencies, logs, code, Git history, and cloud infrastructure. The original manuals and per-module cost guides define owner-controlled final cleanup.

## External reviewer checklist
- [ ] LAB-16: Approved immutable pair across environments.
- [ ] LAB-17: Scoped EKS workload/service deployment proof.
- [ ] LAB-18: Private routing and allowed/denied network tests.
- [ ] LAB-19: Probe/HPA/PDB/rolling update evidence.
- [ ] LAB-20: Reviewed base and environment overlay differences.

See original lab manuals and module runbook for precise acceptance and operation. All checkboxes start unchecked.
