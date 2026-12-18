# LAB 15 — Shift-left DevSecOps controls
**Module 04 / INF-15 / EP-04 / US-015 / TASK-015**

## Gate matrix
| Surface | Tool / policy | Blocking rule |
|---|---|---|
| Source & Git history | Gitleaks | Any detected secret; rotate real secrets, never print raw match |
| Application SAST | Semgrep local rules | All findings/errors (unsafe eval / shell); expand rules after security review |
| Code quality | ESLint, TypeScript, Ruff, tests; optional SonarQube | Any validation failure; configured Sonar quality gate must pass |
| Dependencies/source & images | Trivy vuln/secret | HIGH, CRITICAL, UNKNOWN, any secret; scanner error/missing report blocks |
| Image inventory | Syft CycloneDX | Invalid/empty SBOM blocks |
| IaC | Checkov | Any failed check or tool error; no global soft-fail |
| K8s manifest schema/policy | Kubeconform, Conftest/OPA | Invalid YAML; digest/non-root/private backend policy violations |
| Signature | Cosign | Wrong key, missing/invalid signature, altered evidence block |
| DAST | OWASP ZAP baseline (optional local) | Investigate finding; formal auth and DAST gate in later deployed environments |
| ECR registry scan | BASIC scan-on-push | Any HIGH/CRITICAL, timeout or incomplete scan blocks |

Current GitOps repository contains **only locks** (actual workloads start M05). Validate sample Kubernetes fixture, never apply it. When real Kustomize overlays exist, render each with kustomize build, validate actual schema with matching cluster version, Conftest policy, and review cluster admission. Fixtures aren't deployable app manifests.

## CLI exercises
```bash
# app, from full clone
python3 scripts/security_gate.py source --out /tmp/sia-source-gates
# infra, clean clone
bash security/check.sh
# gitops, clean clone
bash security/check.sh
# optional approved Sonar server, only trusted main runner with restricted token
sonar-scanner -Dproject.settings=security/sonar-project.properties
# SONAR_HOST_URL and SONAR_TOKEN set securely; qualitygate.wait=true. Do not expose to untrusted PRs.
# future local runtime only, approved loopback endpoint
bash security/zap-local.sh 13000
```
Use scanner official versions from organization-approved toolchain. Tool failure blocks mandatory stage; never invent clean findings. Checkov might flag documented sandbox design and shared account controls. Remediate or submit independent risk assessment; no broad skip/soft-fail. Checkov policy exceptions require organization-level explicit decision and separately reviewed rules; default implementation strict all checks. SonarQube and ZAP aren't mandatory unless adopted; no server or endpoint provisioned here. Do not claim SAST rules cover every vulnerability.
Kubeconform requires trusted schema sources (cache pinned Kubernetes schema version; no arbitrary skip missing schema). Conftest validates policy fixture. `security/check.sh` expects invalid fixture code 1. More precise ingress policies and image admission in later labs.

## Controlled exception procedure
- Create Jira risk issue, exact CVE/GHSA, affected component, package and installed version, remediation schedule, named independent security approver.
- Amend app/security/exceptions.json by reviewed PR; expiry UTC date no more than 30 days. Only exact HIGH Trivy vulnerability accepted; CRITICAL and UNKNOWN, secrets and ECR HIGH/CRITICAL never waived. No wildcard or duplicate. Empty policy is shipped. Example **fictional**: see docs/module04/exception.example.json; do not activate automatically.
- Evidence includes exception issue ID, severity counts and signed hash of the policy. Review expiration each day and security findings at release. The approval field is metadata, not proof of real approval; reviewer workflow required. Rescan on fix or expiry.
- Security evidence includes redacted summary (no Match, token or raw secrets). Security review, root cause, remediation and retest linked to Jira.
 
## Acceptance / Definition of Done
All applicable gates run and stop on failure; approved exception expiry and rejected critical/secret cases proven. For isolated fixture demonstrate policy pass and rejection, signature tamper rejection, synthetic secret detection, dependency/SAST positive and negative. Hosted server approvals, actual registry DB scanning, schema and runtime DAST require external validation. Evidence contains tool versions, date, scope, exit code, hash and actual/simulation label. Sign off independent security reviewer; no vulnerabilities described as remediated until actual scan.
