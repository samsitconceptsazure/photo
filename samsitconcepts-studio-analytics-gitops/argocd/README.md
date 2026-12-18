# Argo CD configuration boundary
Module 06 creates AppProjects and Applications with restricted namespace access, read-only Git credentials, appropriate sync settings and deployment history. No Argo CD application or Kubernetes reconciliation is enabled by Module 02. Application CI never receives EKS deployment credentials.


## Module 05 update
Do not point native Argo CD at these overlays: the release Component is rendered ephemerally from the lock by scripts/render_overlay.py. M06 must implement approved restricted rendering integration and reconciliation. No Argo Application created yet.


## Module 06 active implementation
The CMP plugin and image context builder, AppProject/Application generator, evidence policy, restricted namespaced bootstrap and hook implementation are delivered. Approved Git config is independently baked; release-lock is authoritative. Install only in separately verified sandbox with real evidence and external approval. DEV auto, QA/PROD manual. No existing Argo installation is modified by this ZIP. See cumulative docs/module06/OPERATOR-RUNBOOK.md.
