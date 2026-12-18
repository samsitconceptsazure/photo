# Module 06 — Argo CD & GitOps Continuous Deployment
Cumulative milestone 06; LAB21–24. Start after completing real Module 04 release gates and Module 05 sandbox checks. No existing Studio Intelligence production resource is in scope.
- [LAB21 architecture and configuration](../labs/LAB-21.md)
- [LAB22 reconciliation and drift](../labs/LAB-22.md)
- [LAB23 promotion and approvals](../labs/LAB-23.md)
- [LAB24 sequencing and hooks](../labs/LAB-24.md)
- [Operator runbook](OPERATOR-RUNBOOK.md), [test ledger](TEST-SCENARIOS.csv), [cost and cleanup](COST-CLEANUP.md)
- [Argo architecture](../diagrams/m06-argocd.png) and [dependency-aware deployment](../diagrams/m06-waves.png)
- [Executed validation](../../evidence/module06/VALIDATION.md)

## New code
GitOps: scripts/argocd_generate.py (CMP), argocd/cmp (plugin and image), scripts/prepare_cmp_context.py, scripts/argocd_admin_bundle.py (review-only administration generator), scripts/approval_draft.py, scripts/drift_compare.py, scripts/validate_argocd_crds.py, security/check_argocd_preview.sh. Infrastructure: read-only scripts/verify_argocd_scope.py. Existing release-lock schema and promotion/rollback PR contract remain unchanged. Bitbucket validates, signs and proposes Git changes; Argo CD alone applies the desired application state.

## Local validation
From cumulative root with approved Python/PyYAML, Kustomize, Cosign, Kubeconform and Conftest:

    bash scripts/run_module06_tests.sh
    python3 scripts/demo_module06_signed_cmp.py /tmp/studio-m06-fixture-new
    cd samsitconcepts-studio-analytics-gitops
    bash security/check.sh
    bash security/check_argocd_preview.sh

Fixture uses real locally generated Cosign keys and Kustomize but fictional artifact references, fake scans/approvals and no images. Never apply its results. Shipped locks remain uninitialized. Generate real admin bundle only after sandbox approval and trusted CMP publication. Normal plugin rejects null lock, simulation, missing/tampered evidence or unapproved QA/PROD.

## Design choice
Trusted app verifier, renderer and complete approved manifest YAML tree are baked into a separately reviewed CMP image. Git checkout must match baked config fingerprint; only schema-v1 release lock varies on release PR. Config changes require coordinated reviewed CMP image refresh. Evidence and approval files supplied by independent custodian outside Git via pre-provisioned read-only PVC. Git evidence references alone do not establish authorization. No DB migration executed (LAB29); no public ingress, runtime Pod Identity or real production use.
