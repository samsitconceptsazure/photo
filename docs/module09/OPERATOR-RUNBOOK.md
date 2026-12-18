# Operator runbook — LAB33–35

## 0. Guardrails and prerequisites

Only use an authorized dedicated learning AWS account, region us-east-1, separate private Bitbucket repos and separate Databricks sandbox. Do not use employer account, data, domain or credentials. Complete Module 01–08 prerequisites, budget, private cluster, profiles, platform SA/network prerequisites, IAM and data owner approvals. Use actual IDs from the sandbox inventory, never examples. Verify account and context before any CLI activity:

```bash
export AWS_PROFILE=YOUR_APPROVED_TRAINING_PROFILE AWS_REGION=us-east-1
aws sts get-caller-identity --profile "$AWS_PROFILE" --region "$AWS_REGION"
kubectl config get-contexts
# set CTX to the independently verified dedicated sandbox context
kubectl --context "$CTX" config view --minify
argocd context
```

Review output locally and redact before storing. Never export raw env, secrets, OIDC assertion/cookie, DB auth token, AWS creds, OAuth response, raw prompts, customer data or credential-bearing URLs. Only public key and hashes may be retained. No public port 8000. Never use kubectl apply for app release, kubectl set image, rollout undo, Argo partial sync or direct Bitbucket → Kubernetes. Separate platform configuration changes require their own review. Module 07/08 secure profile currently DEV-only; do not change to QA/PROD by editing a field. Secure QA and PROD must be designed, isolated and tested with approved identities/config/network and trusted CMP changes. The M09 production path intentionally remains gated until these prerequisites are satisfied.

## 1. Test levels and host execution (LAB33)
From cumulative root, approved Python 3.12 linux/amd64, Node 22 and checksum-reviewed tools:

```bash
# Complete cumulative suite, requires PostgreSQL server, Kustomize,
# Kubeconform schema access and Conftest; missing tools fail closed.
bash scripts/run_module09_tests.sh

# Focused offline governance tests (no AWS calls):
bash scripts/run_module06_tests.sh
cd samsitconcepts-studio-analytics-gitops
python3 -m unittest discover -s tests -p 'test_module09.py' -v
bash security/check_module09_preview.sh
cd ..
# Actual signed fictional release comparison; use a fresh local output dir.
python3 scripts/demo_module09_signed_cmp.py /tmp/studio-m09-fixture-NEW
```

The signed fixture deliberately uses fictional ECR records and artificial test evidence only inside a temporary directory; never publish to the custodian volume or apply output YAML. It tests actual Cosign verification and Kustomize plus evidence attachment tamper rejection, not real scan or release. Preview rendered manifests are not live deployments.

Application repo:
```bash
cd samsitconcepts-studio-analytics
bash scripts/ci_frontend.sh
bash scripts/ci_backend.sh  # includes PostgreSQL migration gate
bash scripts/ci_e2e.sh      # requires Git repo and isolated runner; npm ci & locked Python install
# These steps create ci-evidence/* locally (not committed). The hosted E2E artifact
# contains exact commit, build number, log hash; release script checks before STS/publish.
```

Frontend and backend PR checks run in parallel; only when success does isolated loopback E2E run. Main and manual release pipeline repeat them. PR runner no credentials or Docker socket. Suspected dependency outage is simulated by stopping the disposable backend and asserting graceful UI degradation and recovery. Existing security checks and scan policies remain mandatory; don't skip unavailable tools. Hosted pipeline validation requires actual Bitbucket account and entitlement.

Bitbucket console: Repository Settings > Branch restrictions / merge checks; require approved PR, successful latest checks and no direct main push; reject if approvals stale. Pipelines > select PR or main build > inspect Frontend, Backend, source security, E2E and artifacts. In dedicated branch introduce failing assertion, confirm no E2E/release; fix and create new commit; no destructive cloud actions. On custom release-sandbox, E2E preceding manual gated build/sign, independent OIDC identity; GitOps proposal separate token. GitOps PR pipeline now includes M09 preview and test suite. Do not export CI tokens to logs. Actual hosted validation required.

## 2. Execute 25 scenario matrix with appropriate environment
Read TEST-SCENARIOS.csv. Local unit, contract/mock, schema and host HTTP results are retained as local evidence only. The trusted gate accepts only separately observed live-training-sandbox evidence. Use disposable/synthetic data and independent reviewer. For secure DEV perform allowed 12 subset T01–06,08,10–12,21–22 before QA; QA full 25 before sandbox PROD. In QA, execute security, failure and recovery tests in controlled isolated windows, never disrupt employer production. Regression testing includes both old and new reader against expanded schema. Negative tests are successful when the prohibited action is denied as expected.

- Application: approved loopback port-forwards from separate terminals, no external API exposure. See section 5 for exact commands; run curl with normal TLS validation on approved browser edge.
- Identity: ALB console Listeners > verify existing HTTPS listener with authenticate-oidc action and target group; Google OAuth app in sandbox only. Authorized test user signs in via browser, confirms synthetic UI, logout/expiration under approved session timeout. Unauthorized account and expired assertion denied. Do not screenshot cookies or headers. Local claim fixtures do not prove Google SSO.
- Database: see M07/M08 runbooks. For T09, DBA connects to a disposable PostgreSQL test DB with approved test identity and TLS (not master secret in app). Run:
```bash
# psql connection parameters are approved and supplied securely by DBA.
# Only dedicated isolated test DB; SQL uses a temp table and rolls back.
psql -v ON_ERROR_STOP=1 -f samsitconcepts-studio-analytics-infra/environments/application-integrations/sql/lab33-isolated-crud.sql
```
Verify authorized test CRUD and API role read-only using reviewed synthetic grants. Never grant app DML or TEMP to pass the test. For T10 run real PostgreSQL migration gate, verify Aurora IAM connection and exact schema version, locking, transaction outcome from PreSync logs and DBA evidence. Use local failure tests first; no production schema changes for fault injection.
- Secrets/SSM: IAM console role policies and Pod Identity association; verify exact references by runtime using existing M07 safe checks. Confirm CloudTrail read event metadata where configured (not secret value) and deny unrelated approved dummy reference. AWS access simulation is helpful but not full live authorization. Do not use get-secret-value output as evidence.
- S3/Bedrock/Databricks: follow M08 operator runbook. Authorized private API operator explicitly executes approved synthetic probe only once within budget. Example secure DEV:
```bash
kubectl --context "$CTX" -n api-dev exec deploy/studio-analytics-api -- python -m app.integration_probe aurora
kubectl --context "$CTX" -n api-dev exec deploy/studio-analytics-api -- python -m app.integration_probe s3
kubectl --context "$CTX" -n api-dev exec deploy/studio-analytics-api -- python -m app.integration_probe bedrock
kubectl --context "$CTX" -n api-dev exec deploy/studio-analytics-api -- python -m app.integration_probe databricks-sql
kubectl --context "$CTX" -n api-dev exec deploy/studio-analytics-api -- python -m app.integration_probe databricks-ai
```
S3 probe covers both T13/14, retain separate observations. This writes one synthetic object only in approved DEV/QA. Never write during post-PROD smoke. Bedrock/AI probes incur charges, fixed prompt, no auto retry. SQL probe exact synthetic Gold/Silver counts, independent principal from AI. Databricks workspace > Catalog Explorer > synthetic catalog; SQL Warehouse > query history; serving endpoint > usage/AI Gateway policy, no real data. External model endpoints/limits require approval.
- HTTPS/WAF: EC2 > ALB listeners, ACM certificate details, WAF association; run curl using valid sandbox DNS. Test WAF benign header using separately approved test rule in isolated environment; no penetration test or destructive request. Inspect WAF sampled requests sanitized. No -k/--insecure.
- Private network: EKS workloads and services (ClusterIP), NetworkPolicy + CNI enforcement; authorized UI to API works, test controlled unauthorized namespace denies access with an approved disposable test pod, no public ingress. Confirm security groups and no network path from public internet. Pod Identity console EKS > Access > Pod Identity associations; check correct namespace/service account and scoped role; avoid printing temporary credentials.
- Reliability: see section 5 and recovery runbook. Watch deployments before/during/after a controlled rollback rehearsal and record actual timings/available replica counts. CloudWatch metrics validate same release window, not invented thresholds.

Each case: record ID, PASS/FAIL/NOT_RUN, source revision, immutable pair, observed UTC, runner/operator and actual sanitized output. Cases with skipped checks, unknowns or wrong environment are NOT_RUN or FAIL. A positive mock or a local HTTP test does not authorize promotion.

## 3. Independent custody, policy and approvals (LAB34)

Platform admin and security officer review source changes and rebuild reviewed digest-pinned CMP as LAB21–24. Use verified Kustomize and Cosign executable hashes. New prepare_cmp_context.py bakes assurance module. Example policy at argocd/examples/policy.m09.json.example; replace placeholders with approved sandbox account/prefix, public-key fingerprint, exact principal allowlists and enable only reviewed environments. Seven roles must be distinct approvers and not PR author. Authenticated external change record proves identities; strings alone don't verify real user identities. Keep least-privilege roles and role separation.

GitOps + Argo operator permissions: only dedicated release service/operator identity allowed full sync in QA/PROD; no human general sync token, override, revision override, selective sync, patch/apply/exec by CI, or ability to write trusted policy/evidence. Use broker/control-plane approval service (external integration required) that allows only full sync, current protected revision, approved ticket and window. RBAC alone cannot distinguish all selective sync parameters. Privileged admins can bypass; monitor and review break-glass. M09 entrypoint demands strict policy for QA/PROD and DEV rollback; old reviewed CMP must be replaced before claiming M09 control. If existing M06 approval legacy locks, don't attempt retroactive release with missing evidence.

Evidence custodian (not CI/release PR author or deployment operator) securely mounts approved evidence read-only at /approved-evidence. Source gating preserves M06 signature, existing files and release metadata. Directory:
```text
approved-evidence/
  releases/<canonical release SHA256>/release.json
  releases/<canonical release SHA256>/security-envelope.json
  releases/<canonical release SHA256>/security-envelope.sig
  releases/<canonical release SHA256>/... verified security artifacts
  approvals/qa.json or prod.json or dev.json (rollback)
  assurance/<canonical destination lock SHA256>/
    report.json
    authorization.json
    artifacts/T01.txt ... exact required test identifiers
    artifacts/qa_signoff.txt
    artifacts/security_review.txt
    artifacts/digest_verification.txt
    artifacts/protected_pr.txt
    artifacts/database_readiness.txt
    artifacts/monitoring_readiness.txt
    artifacts/rollback_readiness.txt
```
Strict mode checks sanitized attachment files ≤1MiB and exact SHA-256. Report binds upstream GitOps revision (independently check actual upstream deployment), destination release SHA, trusted config hash, signed envelope hash and source environment. Observations must be within 48h before approval, all required PASS. Custodian verifies the substantive evidence, role identities, and exact upstream lock/release from protected Git history. Review seven readiness artifacts; no fake sample passes. Existing two distinct legacy reviewers must be included among seven approved roles. Approval binds canonical report+lock SHA, action, target env, change ticket, previous ancestor revision (rollback), exact config and bounded UTC window ≤24h from approval. Expired authorization cannot start new sync. Draft example is PENDING and not an approval.

From protected GitOps clone, propose QA from DEV or PROD from QA with existing scripts (no custom image input):
```bash
git switch main && git pull --ff-only
git switch -c promotion/SIA-REPLACE-qa
python scripts/gitops_release.py promote --env qa --evidence "EVIDENCE:APPROVED-RECEIPT-REF"
git diff -- overlays/qa/release-lock.json
# commit approved exact pair and open PR using LAB23 procedures
```
Use actual Jira key, not literal placeholder. Repeat PROD only after QA qualification. Use GitOps proposed exact branch content for draft; independently reviewed config bundle must match. Custodian:
```bash
# define TRUSTED and STORE to authorized local mounts
python scripts/approval_draft.py --repo . --trusted "$TRUSTED" --env qa --ticket "$TICKET" --out /tmp/legacy-approval-draft.json
python scripts/release_assurance.py draft --repo . --trusted "$TRUSTED" --store "$STORE" --env qa --out /tmp/report-draft.json
```
Both drafts PENDING. In Jira sandbox issue: associate source Jira story, app SHA, PR, build, both image digest pairs, GitOps PR, QA report, SAST/scanner/SBOM/signature and exceptions under organizational policy, DB backup/compatibility and ops rollback/monitoring; include release window and scope. Product Owner business readiness, Tech Lead artifact/config, Security scan/exception, QA test evidence, DBA schema/backup, SRE observability/recovery, Release Manager final authorize. No one approves their own request. Custodian populates actual report/approval after checking all evidence; use independent approved change management system, not editable Git checkout. Generate file hashes with sha256sum; canonical JSON digest function in assurance script (sorted keys and compact JSON). Commit/merge approved PR after Bitbucket checks; recheck lock/config hashes if anything changes. Custodian places approved exact records in trusted store. Record change ticket and current merged Git SHA. Recheck actual revision and correct trust policy/credentials before full sync:
```bash
python scripts/release_assurance.py verify --repo . --trusted "$TRUSTED" --store "$STORE" --env qa --policy "$POLICY_JSON"
```
This checks records and current window, not signature (CMP independently verifies signature), no API/deploy. Negative tests: missing case, FAIL, wrong digest, wrong environment, stale report, tampered file, unauthorized role, same reviewer, PR-author approval and closed window block. A test fixture that passes is not an authorization.

## 4. Argo CD full sync and release ordering (LAB35)

Application owner verifies dedicated Argo instance is using new digest-pinned CMP, readonly approved evidence, restricted projects/namespaces, QA/PROD no autosync. DEV auto only for signed promotion. From approved GitOps merge revision, compare Argo Diff. Reject if out-of-scope resources, unexpected image digest or protected config changes. Application source target main must not have moved since review. Configure release broker to enforce approved current revision. In Argo console select correct application → Diff → SYNC whole application ONLY; no selective sync, prune, force, replace or revision override. Release authority, not Bitbucket, triggers approved sync. CLI equivalent only inside approved release operator/broker:
```bash
argocd app get "studio-analytics-$ENV" --hard-refresh
# Compare live desired revision with reviewed merged SHA; abort if different.
# Authorized operator ONLY, during reviewed window:
argocd app sync "studio-analytics-$ENV"
argocd app wait "studio-analytics-$ENV" --sync --health --operation --timeout 900
```
Full sync ordering: wave -5 time check, then -1 metadata or approved migration, then Sync configs/services, backend wave 0, frontend wave 1, other resources wave 2, PostSync smoke 10. M08 migration prerequisites must preexist; secure DEV rollback replaces migration with metadata preflight. Failure stops sync; collect Job/operation evidence promptly as successful hooks may be deleted. PostSync health does not prove Google, private API boundary, external dependencies or CloudWatch. No guaranteed zero downtime.

## 5. Read-only rollout observation and smoke
Choose namespaces: prod ui/api, qa ui-qa/api-qa, dev ui-dev/api-dev. Example:
```bash
kubectl --context "$CTX" -n "$API_NS" rollout status deploy/studio-analytics-api --timeout=600s
kubectl --context "$CTX" -n "$UI_NS" rollout status deploy/studio-analytics-ui --timeout=600s
kubectl --context "$CTX" -n "$API_NS" get rs,pods -l app.kubernetes.io/name=studio-analytics-api -w
# In separate terminals, inspect old/new RS, ready and available counts; stop watch once complete.
kubectl --context "$CTX" -n "$UI_NS" get rs,pods -l app.kubernetes.io/name=studio-analytics-ui -w
# Loopback port forwards in separate terminals (never bind 0.0.0.0):
kubectl --context "$CTX" -n "$UI_NS" port-forward svc/studio-analytics-ui 13000:3000 --address 127.0.0.1
kubectl --context "$CTX" -n "$API_NS" port-forward svc/studio-analytics-api 18000:8000 --address 127.0.0.1
```
From GitOps clone on trusted observer workstation (read-only K8s/Argo resources; explicit context and reviewed Git SHA):
```bash
python scripts/deployment_verify.py --repo . --env "$ENV" --context "$CTX" --revision "$MERGED_SHA" --profile aws-secure --out /tmp/m09-observation-NEW.json --confirm-dedicated-sandbox
```
Use local-demo only for isolated practice; secure QA/PROD not currently configured. Verifier requires Argo Synced/Healthy, successful full operation at exact revision, rollout updated/available/ready and observed generation, owned pods, running imageID matching locked single-platform repo@digest, metadata, ClusterIP/no API ingress, and loopback startup/liveness/readiness, dependency and version for both workloads. It does not verify external TLS, actual target group, independent Kubernetes network enforcement or per-pod HTTP. Some runtimes expose config ID or child manifest digest; verifier rejects rather than guessing. Resolve registry/runtime mapping with approved evidence, do not weaken comparison; builds require linux/amd64 single-manifest relationship. No secrets or raw JSON captured by script. If unhealthy, stop and initiate recovery assessment.

## 6. Edge and monitoring evidence before confirmation
AWS console EC2 > Target Groups > select approved exact frontend group > Targets verify healthy and mapping to intended UI workload (IP/instance architecture reviewed), not unrelated or stale targets. ALB listeners, ACM cert and WAF association unchanged. Use approved HTTPS URL with no secrets:
```bash
aws elbv2 describe-target-health --target-group-arn "$UI_TG_ARN" --region us-east-1 --profile "$AWS_PROFILE"
aws elbv2 describe-listeners --load-balancer-arn "$ALB_ARN" --region us-east-1 --profile "$AWS_PROFILE"
aws wafv2 get-web-acl-for-resource --resource-arn "$ALB_ARN" --region us-east-1 --profile "$AWS_PROFILE"
curl --head --max-time 10 "https://$APPROVED_TRAINING_HOST/"
```
SSO redirect is expected when unauthenticated; verify normal browser login using test account, TLS certificate and actual UI response. Critical safe smoke: read-only synthetic Aurora aggregate and approved SQL read; verify dependencies without S3 writes/migration/AI charge in PROD smoke. Use prequalified sandbox evidence or separately approved bounded read-only probe. No real data or disabling authentication. Check negative authorization, WAF and backend privacy evidence from approved QA and actual configuration.

CloudWatch > Metrics > ApplicationELB choose exact load balancer and target group. Use approved UTC observation interval after rollout; select RequestCount Sum, HTTPCode_Target_5XX_Count Sum, HTTPCode_ELB_5XX_Count Sum, TargetResponseTime p95. Use 60s periods, seconds → milliseconds. Use maximum of observed per-minute p95 (not whole-window p95). ELB 5xx count separate from target ratio because RequestCount definition differs. Sample read-only metric command (use correct dimensions from actual metrics console):
```bash
aws cloudwatch get-metric-statistics --namespace AWS/ApplicationELB --metric-name RequestCount --dimensions Name=LoadBalancer,Value="$ALB_DIM" Name=TargetGroup,Value="$TG_DIM" --start-time "$START" --end-time "$END" --period 60 --statistics Sum --profile "$AWS_PROFILE" --region us-east-1
aws cloudwatch get-metric-statistics --namespace AWS/ApplicationELB --metric-name TargetResponseTime --dimensions Name=LoadBalancer,Value="$ALB_DIM" Name=TargetGroup,Value="$TG_DIM" --start-time "$START" --end-time "$END" --period 60 --extended-statistics p95 --profile "$AWS_PROFILE" --region us-east-1
# Target 5XX same target dimensions; ELB 5XX use LoadBalancer dimension only.
```
Missing data is not automatically zero; AWS may omit zero-count metrics. Corroborate request/response counts, metric semantics and logs with SRE; if completeness cannot be established flag NOT_RUN. Check CloudWatch logs, app release identifiers, Aurora connections and dependency errors; LAB37 automates monitoring further. No actual SLO assumed; thresholds.json.example sample 15 min, at least 20 requests, target errors ≤1%, ELB errors 0, max-minute p95 ≤1000ms, require SRE/customer signoff and measured baseline. Do not load test production; use small approved synthetic requests.

Independent SRE maps redacted actual observations to edge-review.json.example, referencing recorded approved change and exact lock/revision. Copy approved thresholds to a protected file, not arbitrary edited values. Verify:
```bash
python scripts/release_decision.py --snapshot /tmp/m09-observation-NEW.json --review "$REVIEW_JSON" --thresholds "$APPROVED_THRESHOLDS"
```
HEALTHY_CANDIDATE is a decision support result, not automatic deployment or closure. Release Manager confirms only after all local/live gate evidence and post-deployment checks. If rejected, missing/no data, failure or degraded: stop further promotion and follow recovery runbook. Attach redacted timestamps, checksums, decisions and incident references; no invented KPI.
