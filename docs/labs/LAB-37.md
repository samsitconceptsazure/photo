# LAB 37 — End-to-End CI/CD and Application Observability
**EP-10 / US-037 / TASK-037** • SRE, DevOps, Platform • 3–5h training.
![Observability](../diagrams/module10-observability.png)

## Outcome and steps
1. Review scope and source/dimension ownership in [OBSERVABILITY](../module10/OBSERVABILITY.md). Distinguish native AWS metrics, Bitbucket/Argo external review, and proposed collection.
2. Run local synthetic application using Module 03 lock files; toggle M10_TELEMETRY=true and M10_ENV=local in both processes; verify matching trace ID from UI forwarding and API EMF. Disable toggle and verify no telemetry. Run backend and frontend tests.
3. Review trusted CMP profile (disabled), exact signed source SHA, and configuration fingerprint; execute negative wrong SHA test. Do not deploy through Bitbucket.
4. Use LAB40 step to review the separate monitoring Terraform root. After sandbox approval, configure collector, permissions, CloudWatch dashboard, SNS notification and approved telemetry profile using AWS console/CLI steps in observability manual. Confirm missing data is not proof of health.
5. Validate release correlation, pod/node metrics, Aurora connection metrics, ECR and Argo status, ALB health, NAT, S3, Bedrock and Databricks synthetic probe measurements. Record actual metric queries/UTC/sample size, redacted screenshots, collector status and approved alert receipt. No real customer data or prompt logs.
6. Negative: disabled profile, wrong source digest/commit, unknown route or secret-bearing request, missing collector data, denied unauthorized log access. Use synthetic fixtures only. Optional OTel traces require separate approved installation and real spans.

## Acceptance Criteria
App emits bounded redacted EMF on enablement; same trace ID traverses frontend/API; signed artifact correlation; actual approved sandbox collector and dashboard receive expected metrics; alert notification verified. Existing logging vs proposed controls documented.
## Definition of Done
Reviewed code, automated local checks, independently approved telemetry configuration, actual sandbox evidence and alert routing, cost and retention accepted, no private API change. Local tests do not satisfy live acceptance.
