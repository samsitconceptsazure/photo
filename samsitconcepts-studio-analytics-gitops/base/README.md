# Reusable workload bases — reserved for later labs
The future frontend/backend, network and migration bases belong here. In M02 only the Git release-lock governance contract is active. No Kubernetes YAML is deployable; do not point Argo CD at this directory. LAB 17–24 implement and validate actual Kustomize, app projects, sync and hooks. FastAPI remains private.


## Module 05 update
Frontend and backend bases are now implemented. Use the guarded overlay renderer rather than applying bases directly. Default-deny, DNS allowance, same-environment UI-to-API policy and probes are included.
