# Incident response and troubleshooting — LAB38
All 40 scenarios in [FAULT-ROADMAP.csv](FAULT-ROADMAP.csv) are **potential failures**, not real incidents. Each contains a fixture signal, diagnosis, remediation and prevention. Do not inject live faults without isolated disposable lab authorization, scope, recovery owner and budget.
![Incident response](diagrams/module10-incident.png)

1. Detect from approved CloudWatch alarm, Argo health, failed CI gate or customer symptom. Record UTC detection and release metadata, not customer data.
2. Notify incident lead/SRE and owning team through approved channel; record incident ID, severity, declared impact and next update. Incident commander coordinates communications; on-call lead handles diagnosis.
3. Freeze further promotions by approved GitOps/release control (not global disruption). Preserve evidence privately. Compare Git commit, build, ECR digest, GitOps revision and deployment state. Prioritize dependency, security and customer impact.
4. Use the scenario matrix. Read-only tools: Bitbucket Pipelines logs, AWS CLI, kubectl, argocd CLI, CloudWatch, Databricks approved workspace. Avoid printing tokens, raw config, queries or prompts. Do not disable controls or add broad IAM.
5. Select forward fix, reviewed Git revert with retained digests and compatibility, separate DBA recovery, or external dependency recovery. Follow LAB36; full M09 approval and sync; never auto-restore data. Keep promotion frozen when compatibility unknown.
6. Validate non-destructive smoke, health and observed metrics; capture actual restoration time, scope, verified outcome and approval. Reopen if failed.
7. Closure by incident lead; post-incident review captures technical contributing factors, detection latency, recovery timeline, preventive Jira actions, owners/dates and rehearsal follow-up. No speculative root cause stated as fact.

## Tabletop procedure (safe offline)
```bash
python3 scripts/incident_drill.py F11
python3 scripts/incident_drill.py F40 --validated-fixture
python3 scripts/incident_drill.py F09 --validated-fixture
python3 scripts/incident_drill.py F41  # must fail
```
Default output explicitly simulation, holds pending validation; F32/F40 hold without compatibility even when fixture validation claimed. Flags represent tabletop assumptions only, never live closure. Review 40 outputs in evidence/module10/tabletop-drills.json. For each real exercise require explicit scope, reversible injection, recovery approval, measured results and cleanup. No actual faults injected by script.

## Incident record template
| Field | Evidence |
|---|---|
| Incident ID, severity, owner, UTC opened | |
| Impact / affected environment | |
| Alert source and sanitized observation | |
| Source commit / image pair / GitOps revision | |
| Timeline: detection, triage, freeze, fix, restoration | |
| Root cause / contributing factors (verified) | |
| Compatibility and approval record | |
| Recovery validation / closure authority | |
| Follow-up Jira item, owner, due date | |
