# LAB 38 — CI/CD Alerting and Incident Troubleshooting
**EP-10 / US-038 / TASK-038** • SRE, platform, security, DBA/data engineer • 3–5h tabletop plus separate approved live rehearsal.
![Incident lifecycle](../diagrams/module10-incident.png)

## Hands-on
1. Read [TROUBLESHOOTING](../TROUBLESHOOTING.md) and 40 [faults](../FAULT-ROADMAP.csv). Define approved environment, observer/incident commander, notification route and recovery plan.
2. Run python3 scripts/incident_drill.py F11, F40, F09; review detection, diagnosis, remediation and prevention. All 40 table-top records are in evidence/module10; no real failure asserted.
3. Review tools: Bitbucket run logs; AWS CLI STS/ECR/CloudWatch; kubectl describe/logs --previous; argocd app get/diff; Databricks query history and AI Gateway diagnostics. Use only actual authorized sandbox account/context and redacted records.
4. Verify denied unknown fault (F41), hold without validation and hold F32/F40 even if validated fixture but schema compatibility unknown. Validate fix/rollback via M09 acceptance gates; do not auto-close real incident.
5. Sandbox console CloudWatch Alarms, SNS Topic/Subscriptions, EKS workloads, Argo app status; verify approved test notification with real receipt. Perform fault injection ONLY in disposable authorized sandbox using written rollback and owner acceptance. Record UTC timing, impact, actual observed symptom, remediation, verification and postmortem action.
6. Cleanup temporary fault fixtures/resources and restore approved desired state; verify costs and health.

## Acceptance Criteria
40 unique potential scenarios across CI, GitOps, Kubernetes, security, integrations and release; each has diagnostic, corrective and preventive action. Failure blocks promotion; separate DBA assessment. Actual alert and closure independent validation.
## Definition of Done
Tabletop executed; approved sandbox drills and verified notification, recovery evidence, runbook and follow-up items signed by owner. No actual incidents fabricated.
