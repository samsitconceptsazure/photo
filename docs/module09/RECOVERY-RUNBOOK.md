# LAB36 — Recovery and business continuity

## 1. Stop, classify and preserve
Release Manager blocks further promotion: stop/disable new manual release approvals, lock GitOps merge and coordinate authorized platform operator to terminate in-progress sync only if incident command requests. Do not stop healthy existing service blindly. In DEV consider temporary approved pause of auto sync. QA/PROD manual sync remains restricted. Capture redacted pipeline run, Git/Argo revision, immutable pair, sync history, failing hook condition, rollout state, ALB health, CloudWatch alarm and incident times. Record incident ticket, impact, scope, escalation owner. Do not claim root cause without evidence.

| Failure type | Immediate assessment | Recovery |
|---|---|---|
| Application | image/version discrepancy, bug, CrashLoop, latency | Previous signed digest pair if schema compatible and retained |
| Configuration | trusted config change, IAM, network, wrong reference | Reviewed Git config revert, render and rebuild CMP, check change ownership |
| Database migration | transaction/locking result, schema revision, backup, actual data | DBA decide forward fix, isolated restore or controlled recovery; no automatic downgrade |
| External service | OAuth, S3, Bedrock, Databricks, Google outage | Dependency owner remediate or approved degrade; no assumed provider failover |

Monitor during incident; record start, detect, assess, mitigate, validate, close times in UTC for later DORA/SRE review. Not actual KPI values.

## 2. Previous application version only (LAB36 positive/negative)
From protected GitOps clone verify current state and history:
```bash
git switch main && git pull --ff-only
git log --oneline -- overlays/prod/release-lock.json
git show "$PREVIOUS_FULL_SHA:overlays/prod/release-lock.json"
# Confirm previous revision is an older ancestor of current main.
git merge-base HEAD "$PREVIOUS_FULL_SHA"
```
Use actual approved older full commit. Confirm previous artifact pair from independent release record signed envelope and protected history. ECR console > Repositories > frontend/backend > Images, filter digest exact. AWS:
```bash
aws ecr describe-images --repository-name "$FRONTEND_REPO" --image-ids imageDigest="$PREVIOUS_FRONTEND_DIGEST" --region us-east-1 --profile "$AWS_PROFILE"
aws ecr describe-images --repository-name "$BACKEND_REPO" --image-ids imageDigest="$PREVIOUS_BACKEND_DIGEST" --region us-east-1 --profile "$AWS_PROFILE"
```
Confirm retention of previous digest, SBOM, signatures, scan evidence and prior release qualification. ECR lifecycle expiry may remove old artifacts despite Git history; owner must preserve needed recovery digests per policy, review lifecycle impact. No rebuild and no mutable tag substitute. DBA reviews current schema/version, expanded reader compatibility and backup readiness. Do not run old code against incompatible DB; no such application rollback allowed. Restore data only by authorized decision, not a Git revert.

Fill recovery-review.json.example with verified incident/category, independently reviewed references and true only if proven. Run read-only:
```bash
python scripts/recovery_plan.py --repo . --env prod --review "$RECOVERY_REVIEW"
```
For application, it checks clean Git and historical ancestor exact prior registry pair; output PROPOSE_LOCK_ROLLBACK_ONLY. For config/DB/external category it returns a separate disposition and no application rollback. It never verifies live schema/ECR truth; DBA/custodian must independently substantiate. Negative: missing retention, approval, freeze or compatibility makes plan fail. Recovery case matrix R01–R07 requires independent evidence and distinct reviewers, no local fixtures.
```bash
git switch -c rollback/SIA-REPLACE-incident
python scripts/gitops_release.py rollback --env prod --previous "$PREVIOUS_FULL_SHA" --evidence "EVIDENCE:APPROVED-INCIDENT-REF"
git diff -- overlays/prod/release-lock.json
# Protected PR review and approved merge (not history rewrite)
```
This is an auditable Git revert of desired application digest pair represented by a new lock commit; not git reset, Argo history rollback, kubectl rollout undo or database restore. Validate PR exactly one env lock and older ancestor. Create legacy approval draft and M09 recovery report (R01–07) under new exact rollback lock SHA; prior approval not reusable. Independent role approvals and new window. Use approved full Argo sync only (operator runbook). M09 trusted CMP rollback skips migration hook and retains metadata-only preflight; old image must support current app config. Validate new lock revision, previous exact digests, both probes/readiness, edge and external critical smoke, metrics. If failure still unresolved, incident remains open.

## 3. Configuration, database and external recovery
- Configuration: find approved previous config commit; diff carefully, do not roll back another team's changes. New protected PR for reviewed configuration only, rebuild trusted CMP (config hash changes, new approval required), confirm policy/secret references and compatibility. Never deploy plaintext secrets or restore stale rotated secret values. If secure profile disabled, remove edge first and never publish local-demo as secure.
- Migration failure: record failure Job logs (redacted), RDS cluster state and migration history; test transaction outcome and current schema with DBA. PostgreSQL transaction can roll back changes when failed but do not assume outcome if connection lost or commit ambiguous. Decide forward migration or restore based on confirmed state. Review backups and restorable time:
```bash
aws rds describe-db-clusters --db-cluster-identifier "$APPROVED_TEST_CLUSTER" --profile "$AWS_PROFILE" --region us-east-1 --query 'DBClusters[0].{Status:Status,Earliest:EarliestRestorableTime,Latest:LatestRestorableTime,Retention:BackupRetentionPeriod}'
```
RDS console > Databases > approved isolated cluster > Actions > Restore to point in time; choose verified authorized UTC time, **new** dedicated cluster identifier, reviewed subnet/security/parameter groups, encryption and IAM authentication. This creates billable separate cluster; stop before creation without explicit approval. CLI template for DBA review only (never run automatically; approved inputs required):
```bash
# aws rds restore-db-cluster-to-point-in-time --source-db-cluster-identifier "$APPROVED_TEST_CLUSTER" --db-cluster-identifier "$NEW_RESTORE_CLUSTER" --restore-to-time "$AUTHORIZED_UTC_RESTORE_TIME" --db-subnet-group-name "$APPROVED_SUBNET_GROUP" --vpc-security-group-ids "$APPROVED_DB_SG" --region us-east-1 --profile "$AWS_PROFILE"
```
Validate engine/version, network, KMS and IAM authentication, required writer instances, integrity/counts, restore time, data loss since point, permissions before cutover; separate cutover/cost/cleanup approval. Do not change original or overwrite endpoint automatically. No Alembic downgrade. RPO (acceptable data loss) and RTO (acceptable restoration time) separately agreed and measured with tested incident drill; no stated guaranteed target.
- S3 console approved synthetic versioned bucket > Show versions > inspect exact object versions; CLI read-only:
```bash
aws s3api list-object-versions --bucket "$DEDICATED_BUCKET" --prefix "$APPROVED_SYNTHETIC_PREFIX" --profile "$AWS_PROFILE" --region us-east-1
```
Verify correct version/checksum, restore by copying prior version into new current version only if owner authorizes; never bulk-delete, never restore arbitrary customer objects. Version history has retention constraints. Data restore not part of app rollback.
- External service outage: check approved identity, latency, rate limits and provider health, isolate in QA, notify data/ML owners. Never route automatically Bedrock↔Databricks or increase paid retries without design and approval. Use existing bounded timeouts. No secret disclosure or unsupported failover.

## 4. Release/incident closure
SRE and Release Manager verify healthy exact revision, approved threshold observation, non-destructive tests, business/user validation. Record restoration timings and actual evidence, limitations and corrective actions, incident closure only after owner sign-off. Post-incident review: contributing conditions, detection gap, preventive action, owner, backlog item. Discard no evidence; restrict retention to approved policy. Report if RTO/RPO unvalidated. If rollback incompatible, continue incident and escalate DBA; no forced image change or automated restore.
