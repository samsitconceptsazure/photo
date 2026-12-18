# dev release desired state (training)
The versioned release-lock.json stores an exact application release record and non-secret evidence reference. Initial null means no approved deployment candidate. It is governance metadata, not a Kustomize resource. No credentials, mutable tags or runtime secret values here. Environment-specific config and Kubernetes overlays are built and tested later; all environments are isolated proposed training targets. PROD means production simulation, not an actual production deployment.


## Module 05 update
Use the guarded renderer with --env dev. Raw kustomize build intentionally fails without the generated release component. All shipped locks are empty; do not apply preview. Only this environment supports a guarded candidate for approved sandbox review.
