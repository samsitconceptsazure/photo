# LAB 20 — Kustomize Environment Configuration Architecture
**Module 05 • INF-20 • EP-05/US-020/TASK-020**

## Reusable structure
```text
base/frontend/       Next.js workload, service, SA, HPA/PDB, network policies
base/backend/        FastAPI workload, same reusable structure
overlays/dev/        ui-dev and api-dev, env patches and release-lock.json
overlays/qa/         ui-qa and api-qa, proposed
overlays/prod/       ui and api, review-only
scripts/render_overlay.py
scripts/validate_render.py
security/check_overlays.sh
```
A root overlay composes two namespace-specific Kustomizations and a missing-by-design generated-release Component. Renderer copies only base/overlays into temp root, validates release-lock schema, writes exact image fields and provenance annotations from lock into temporary component, runs Kustomize build with default local file restrictions, validates exact object inventory then deletes temp. No committed duplicate digest patch, no repository mutation. Raw Kustomize build intentionally fails rather than deploy placeholder. All preview YAML is classified and must not be applied. No untrusted remote bases/plugins, secret data or cross-env credentials; reviewed config changes require normal GitOps PR. Approved runner isolated and credential-free. Review code changes to renderer and policies carefully; CI gate is not cluster admission.

## Commands
```bash
cd samsitconcepts-studio-analytics-gitops
python3 scripts/render_overlay.py --env dev --out /tmp/dev.yaml
python3 scripts/render_overlay.py --env qa --out /tmp/qa.yaml
python3 scripts/render_overlay.py --env prod --out /tmp/prod.yaml
python3 scripts/validate_render.py --env dev --file /tmp/dev.yaml
kubeconform -strict -summary -kubernetes-version 1.32.0 /tmp/dev.yaml /tmp/qa.yaml /tmp/prod.yaml
conftest test --policy security/policy /tmp/dev.yaml /tmp/qa.yaml /tmp/prod.yaml
bash security/check.sh
```
Kustomize image digest transform uses both repository and SHA-256 field. Generated ConfigMap names contain content hash and Kustomize rewrites envFrom references; a changed ConfigMap content triggers pod-template update. Review env values: UI INTERNAL_API_URL internal DNS origin port8000 and ENVIRONMENT; API APP_PROFILE=local-demo and ENVIRONMENT (metadata only). Future secret refs, runtime workload identity and external dependency endpoints must be separately validated; deliberately no secret in YAML/Git/artifacts. Prod namespace names are given conceptual current architecture; do not label, delete or modify existing production namespaces.
 
## Bitbucket CI integration
Existing GitOps PR and main pipeline retain LAB08 and LAB15 steps plus actual Kustomize previews, Kubeconform target-version schema and Conftest for each overlay. Configure the isolated scan runner with Kustomize + locked PyYAML (requirements-render.lock), approved Kubeconform and Conftest. Run `bash scripts/run_module05_tests.sh` at cumulative root; `bash security/check.sh` at GitOps repo. Missing tool or malformed config blocks. Bitbucket CI does not call Kubernetes. Uninitialized locks validate with fixture, not real approval. Existing M04 release proposal still writes only DEV lock and exact historical locks. LAB21 will introduce separately approved rendering integration for Argo CD; native direct overlay sync is intentionally not possible yet.

## Tests and DoD
Three renders deterministic, same lock pair across envs, separate DNS namespaces, resources, HPA ranges and config hashes. Test image/digest tamper, mutable image, extra Secret/Ingress, broadened NetworkPolicy, wrong namespace, host networking, invalid resources/probe. Review raw generated file, no placeholder. Actual schemas and policy checked; external EKS server dry-run/Argo integration and environment approvals pending. No direct production deploy.
