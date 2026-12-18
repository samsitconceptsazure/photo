# GitOps repository scaffold
No live Kubernetes resources in milestone 01. Planned base/ contains frontend, backend and reliability resources; overlays/dev, qa and prod contain configuration/digests; argocd/ contains restricted AppProjects and Applications. DEV automation, QA controls and manual PROD approval. PROD means sandbox simulation. Never commit credentials. Later modules implement deployable manifests, prerequisite migrations and rollback safely; no direct Bitbucket-to-production deployment.

## Module 02
Module 02 adds separate release-lock JSON records and promotion/rollback validation. These are governance records only; no Kustomize rendering or Argo CD deployment is implemented. See docs/GITOPS-GOVERNANCE.md.

## Module 03
Module 03 preserves schema-v1 release locks; approved actual registry-reference outputs from application publication may be proposed by LAB08. Fixture tests use fictional references only. No deployable Kubernetes manifests yet.

## Module 04
See cumulative docs/labs/LAB-12.md through LAB-15.md and docs/module04/README.md for the new scanner, CI identity or GitOps policy responsibilities. No cloud resources are created by default.


## Module 05 — active manifests
Use scripts/render_overlay.py and security/check_overlays.sh. Raw builds intentionally fail (ephemeral release component derived from release-lock.json). Preview is not deployable. DEV candidate requires actual lock and verified scope/evidence; no apply or public ingress. Argo integration comes in M06.


## Module 06
Argo CMP implemented under argocd/cmp; trusted renderer scripts/argocd_generate.py. Admin generator requires approved exact repository, image digest, PVC, trust policy and groups. All emitted samples require review. Do not use raw Kustomize build or fixture output. LAB21–24 and operator runbook provide installation, promotion and validation.

## Module 09
New trusted entrypoint requires release assurance policy for QA/PROD and DEV rollback. Evidence store independent; draft files PENDING. See release-assurance/README.md and cumulative docs/module09. Existing legacy local demonstrations remain available, never deploy fictional manifests.

## Module 10
runtime_security/observability.json is disabled by default; enable only via reviewed trusted CMP bundle with exact approved source commit for DEV. Release assurance still controls promotion. A change to config changes reviewed fingerprint; QA/PROD must not be treated as secure live environments. No direct CI deploy access.
