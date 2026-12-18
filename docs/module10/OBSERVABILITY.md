# Observability architecture and operating procedure (sandbox)
This is a proposed additive extension, disabled on delivery. Existing architectural reference: Aurora CloudWatch logging. The capstone has not established actual AWS log export, CloudWatch dashboards, incident notifications, EKS Container Insights, or Databricks telemetry. Do not enable in corporate production. Secure DEV only; QA/PROD are proposed and still require the independent M07–09 security/approval architecture.

![Observability data flow](../diagrams/module10-observability.png)

## Signal inventory and ownership

| Source | Signals | Collection and review |
|---|---|---|
| Bitbucket Pipelines | step duration/status, commit/build, signed release evidence | Bitbucket UI → Pipelines → run; restricted API export by owner, correlate release ID; no credentials from logs |
| ECR | image digest, scan reports, registry events | ECR repository → Images/scan findings; describe-images and describe-image-scan-findings when supported; optional EventBridge event route after approval |
| GitOps / Argo CD | desired commit, sync and health, hook status | Argo application status and deployment history; M09 observation verifier; external monitoring export optional |
| Next.js | bounded server-forwarding count/errors/p95 latency; trace correlation | stdout EMF emitted only on approved enablement; browser/edge traffic monitored separately via ALB |
| FastAPI | request count, 5xx count, latency; allowlisted request label; synthetic integration outcome/duration | stdout EMF, no raw path, query, token, user data or exception message |
| EKS | pod/node restart, availability and utilization | proposed Container Insights add-on/agent; verify cluster support and pricing; kubectl events privately |
| ALB/WAF | target health, LB/target 5xx, target latency, WAF rule metrics | CloudWatch native AWS namespaces; existing WAF/ALB not modified |
| Aurora | DB connections, CPU, errors, existing PostgreSQL logs if configured | AWS/RDS native metrics, RDS log export verification; no SQL literals in evidence |
| NAT | ErrorPortAllocation, bytes and connections | AWS/NATGateway native metrics |
| S3 | daily object count; optional request metrics/CloudTrail data events separately approved | AWS/S3 metrics; access-denied probe result |
| Bedrock | bounded probe latency/failure, native invocation/throttle metrics where enabled | AWS/Bedrock namespace, model dimensions validated with actual approved configuration; no prompt logging |
| Databricks SQL and AI Gateway | bounded probe latency/outcome; warehouse query history, AI gateway usage where available | approved Databricks workspace console/export with redaction; no assumed automatic CloudWatch telemetry |
| Secrets Manager/SSM | authorized runtime request outcome, approved CloudTrail audit | no secret content; confirm CloudTrail retention and log access |

## 1. Local implementation and test
Run in application repo (dependencies from M03/M07):
```bash
cd backend
M10_TELEMETRY=true M10_ENV=local APP_PROFILE=local-demo python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
# separate terminal in frontend
M10_TELEMETRY=true M10_ENV=local INTERNAL_API_URL=http://127.0.0.1:8000 npm run dev
curl --fail http://127.0.0.1:3000/api/dashboard
```
Use a test server and synthetic data only. Record frontend stdout event and backend event matching the 32-hex trace_id. It is W3C-style correlation, not a sampled distributed trace. Metrics use only Environment/Service and bounded Dependency dimension; never dimensions for digest, trace, user, route, build or commit. SDK / auth failures remain redacted. Backend logs include HTTP health probes; tune collection/aggregation to avoid cost/noise. Frontend forwards count only, not end-user request totals. Backend error metric counts 5xx, frontend counts unsuccessful internal fetch. No collector is installed by this change.

## 2. Sandbox prerequisites and AWS console
- Cloud owner confirms sandbox account, region us-east-1, VPC and EKS ownership; permit approved monitoring resources only. Confirm exact ALB/target group ARN suffix, DB instance, cluster, NAT and S3 bucket. No real credentials in git.
- In IAM/CloudWatch/KMS review an approved existing symmetric regional key with service policies allowing CloudWatch Logs and encrypted SNS publish by CloudWatch alarms and permitted identities. Use scope and encryption context; never attach wildcard unrelated key access. Review alarm topic resource policy/source account; subscribe only authorized notifications. Terraform LAB40 creates log group, SNS topic, dashboard and five alarms. It does not create any subscription, add-on or collector.
- Console EKS → Clusters → approved sandbox → Add-ons / Observability: obtain platform permission and validate compatible CloudWatch Observability add-on, costs and dedicated collector IAM identity. Configure approved collector to ship **unmodified JSON EMF stdout records** to the dedicated log group (/studio-analytics/<prefix>/application). Default Container Insights application group routing is different; confirm chosen group and parser preserves EMF object, not an escaped string. Allow the collector scoped CreateLogStream/PutLogEvents; applications do not need CloudWatch IAM API credentials. Private egress or approved connectivity required.
- Optional OpenTelemetry/ADOT: approve SDK and collector separately; choose authenticated/restricted internal OTLP receiver, resource attributes service.name/deployment.environment.name, bounded sampling, memory/batch limits, approved exporter and dedicated workload identity. Disable sensitive attribute capture (authorization, headers, request/response bodies, prompts and query text). X-Ray or approved tracing backend must be configured; no automatic installation or traces claimed.
- Review CloudWatch → Dashboards → project dashboard and Alarms → All alarms; SNS → Topics → subscriptions, confirm authorized destination by owner. Alarms begin INSUFFICIENT_DATA when missing; missing data is not a healthy release. Evaluate separately measured canary/collector health; no synthetic failure of production.
- Configure source-commit review in GitOps runtime_security/observability.json: enabled=true, environment=dev and exact approved source SHA of a signed release containing M10 app code. Rebuild independently reviewed CMP from new trusted context, update signed configuration fingerprint and review full-sync via prior modules; no direct CI to EKS. All shipped settings disabled; rollback requires approved config/commit change (or disabling telemetry) then new reviewed CMP and M09 assurance. Do not bypass approval.

## 3. Read-only CLI validation
Use approved CLI credentials, known context and exact named resources. Store raw outputs privately and capture only redacted lines.
```bash
aws sts get-caller-identity
aws cloudwatch list-dashboards --dashboard-name-prefix "$PREFIX"
aws cloudwatch describe-alarms --alarm-name-prefix "$PREFIX"
aws logs describe-log-groups --log-group-name-prefix "/studio-analytics/$PREFIX/application"
aws cloudwatch list-metrics --namespace StudioAnalytics --dimensions Name=Environment,Value=dev
kubectl --context "$DEV_CONTEXT" get pods -n "$DEV_UI_NS"
kubectl --context "$DEV_CONTEXT" get pods -n "$DEV_API_NS"
argocd app get studio-analytics-dev
```
CloudWatch Logs Insights query in the designated app group (run over approved bounded period):
```sql
fields @timestamp, Service, event, operation, outcome, RequestLatencyMs, IntegrationLatencyMs, GIT_COMMIT, M10_IMAGE_DIGEST, trace_id
| filter ispresent(trace_id)
| sort @timestamp desc
| limit 30
```
Inspect matching trace_id between UI and API, signed SHA/digest in release metadata, not arbitrary client-supplied identity. For Bedrock and Databricks verify separately named endpoint/model, use synthetic operator probes only subject to M08 cooldown and quotas. In CloudWatch → Metrics → StudioAnalytics confirm expected dimensions and numeric datapoints; missing data requires collector/identity investigation. Do not fake telemetry or set alarm state to imply actual failures. Actual alarm notification test can use a separately reviewed dedicated sandbox alarm and explicit test notification; capture receipt, status, timestamps and cost.

## Acceptance and negative tests
Disabled profile emits nothing; enabled approved source emits valid bounded EMF, no secret/path/query leakage; wrong source SHA refuses render; no change to private backend topology, auth, approvals or permissions. Confirm dashboard/native and custom signals, alarm subscription and real cross-service sample before claiming live readiness. No log/trace values with secrets. Validate missing metrics, unavailable collector and denied unrelated log access without modifying real service.

Optional collector starter example: infrastructure repository docs/observability/otel-collector.example.yaml (conceptual ADOT config, unverified distribution compatibility; not deployed). Mount approved mTLS certificates, restrict receiver to specifically authorized workloads, configure dedicated X-Ray exporter identity, review resource attributes/events/span names and data redaction at the SDK before enablement. Listed attribute deletion is not exhaustive; do not enable instrumentation that collects sensitive contents. Actual app currently emits correlation only, not OTLP spans; implementing approved OTel SDK and sampling and exercising end-to-end traces is an external step.
