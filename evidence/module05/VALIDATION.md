# Module 05 validation — cumulative milestone 05

## Executed in the build environment

- All 164 cumulative Python unittest cases passed (root 9, application 73, GitOps 63, infrastructure 19), 46 additional tests versus milestone 04. See cumulative-unit-tests.txt. These are host-based unit, integration and fixture tests, not live cloud or running container tests.
- Actual Kustomize v5.7.1 rendered DEV (21 objects), QA (20) and PROD (20). All 61 manifests passed strict Kubeconform validation against selected Kubernetes 1.32 schemas. Conftest workload rules passed 610 evaluations (210 + 200 + 200); the intentional insecure fixture was rejected. See schema-policy-actual.txt. Schema/policy checks do not execute any workloads.
- Deterministic preview render and synthetic release-lock promotion and rollback exercised real Git and Kustomize with fictional digest references; three included YAML renders are illustrative, NOT deployable.
- Actual local Cosign signing and verification of a fictional envelope with an ephemeral key exercised the trusted DEV candidate renderer; tampering was blocked. See signed-fixture-actual.txt. This is not actual AWS KMS/OCI/ECR or hosted Bitbucket signing evidence.
- Positive/negative scope, smoke-response and manifest guard tests passed; cluster and HTTP responses used test fixtures, not actual EKS or ALB.
- Existing M04 security findings and unavailable scans remain open: see M04 evidence. No new assurance of image vulnerability status is claimed.

## External requirements / not executed
Real Docker builds, actual ECR immutable release publication, hosted Bitbucket merge controls, full live scanner execution, access/ownership verification, KMS-backed provenance, EKS connectivity and API server validation, running workloads, real probes, NetworkPolicy enforcement, HPA metrics/load, rolling update availability, PDB eviction behavior, ALB/TLS/SSO and production readiness remain pending. No AWS or Bitbucket resources were created or modified. Required sandbox approval and live pass/fail criteria are in LAB16–20 and TEST-SCENARIOS.csv.

All delivered release locks are uninitialized. Preview uses fictional digests. Candidate rendering is DEV-only, requires actual scoped release lock and independently verified evidence, and never applies anything. Native Argo rendering cannot consume the intentionally absent generated component; an approved restricted rendering integration and Argo deployment controls are Module 06 (not installed yet). This training application remains local-only/unauthenticated; do not enable public access. Existing Studio Intelligence production resources are outside scope. Actual pod identity, secrets, data integrations and authentication are later modules.
