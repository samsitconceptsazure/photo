# Module 05 — Kubernetes Deployment and Configuration Management
**Cumulative milestone 05: LAB16–20.** Start here after Module 04. All three repos retained, original release contract unchanged.

## Reading order
1. [LAB16](../labs/LAB-16.md): exact pair promotion, signed evidence and rollback.
2. [LAB17](../labs/LAB-17.md): EKS ownership, Kubernetes deployments/services and DEV sandbox.
3. [LAB18](../labs/LAB-18.md): private networking and positive/negative traffic validation.
4. [LAB19](../labs/LAB-19.md): probes, HPA, PDB, topology, rollouts and failure exercises.
5. [LAB20](../labs/LAB-20.md): Kustomize rendering, config isolation and integration with CI.
6. [Tools, constraints, cost and cleanup](TOOLCHAIN-COST-CLEANUP.md); [test ledger](TEST-SCENARIOS.csv).
7. [Validation evidence](../../evidence/module05/VALIDATION.md).
8. Architecture figures: [workload and private networking](../diagrams/m05-kubernetes.png), [immutable promotion](../diagrams/m05-promotion.png).

## Local quickstart (no AWS changes)
Install Python 3.12 Linux amd64, approved Kustomize, Kubeconform and Conftest. Install hash-locked PyYAML in an isolated validation venv (see toolchain). From cumulative root:
```bash
bash scripts/run_module05_tests.sh
cd samsitconcepts-studio-analytics-gitops
bash security/check.sh
python3 scripts/render_overlay.py --env dev --out /tmp/studio-dev-preview.yaml
python3 scripts/render_overlay.py --env qa --out /tmp/studio-qa-preview.yaml
python3 scripts/render_overlay.py --env prod --out /tmp/studio-prod-preview.yaml
```
All shipped locks are empty (not approved for deployment). The preview renderer uses deterministic fictional release references for empty locks, classifies every object as preview and never applies anything. Do not apply preview. Actual CI reads candidate lock if initialized, generates an ephemeral Kustomize Component with the exact digest pair, strictly checks the render, validates schema and policy, then deletes the temporary directory. Direct raw overlay builds intentionally fail because the generated component is not stored in Git. This keeps the Module 02/04 one-file lock PR contract and avoids a separately editable image pointer.

Only DEV sandbox rendering can generate an executable candidate from an actual lock, with independent M04 signature verification, matching ECR scope and approved account. Operator must separately validate the cluster and review server dry-run / diff. No automated apply here. PROD remains review-only, in namespaces ui/api of the conceptual existing architecture. The training UI is unauthenticated and synthetic: it is NOT ready for public access. No public Ingress, cloud resource recreation, real secrets, Pod Identity, Argo CMP or Argo sync. In LAB21 configure approved Argo CD rendering integration (e.g. restricted audited CMP executing this renderer with separately designed verification and authorization); do not point native Argo directly at these staged overlays.


## Subsequent milestone
Module 06 supplies restricted CMP integration (review docs/module06/README.md). The M05 local preview/manual sandbox paths are unchanged; Argo paths use the new independently trusted renderer.
