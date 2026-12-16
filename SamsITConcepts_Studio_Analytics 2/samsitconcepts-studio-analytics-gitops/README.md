# GitOps repository scaffold
No live Kubernetes resources in milestone 01. Planned base/ contains frontend, backend and reliability resources; overlays/dev, qa and prod contain configuration/digests; argocd/ contains restricted AppProjects and Applications. DEV automation, QA controls and manual PROD approval. PROD means sandbox simulation. Never commit credentials. Later modules implement deployable manifests, prerequisite migrations and rollback safely; no direct Bitbucket-to-production deployment.

## Module 02
Module 02 adds separate release-lock JSON records and promotion/rollback validation. These are governance records only; no Kustomize rendering or Argo CD deployment is implemented. See docs/GITOPS-GOVERNANCE.md.
