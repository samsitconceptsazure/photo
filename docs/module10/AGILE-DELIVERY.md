# Jira and engineering KPIs — proposed plan
Artifacts: [JIRA.csv](../JIRA.csv) is the 170-item planning inventory; [DELIVERY-TRACKER.xlsx](../DELIVERY-TRACKER.xlsx) is an editable workbook with overview, all mapped items, and blank KPI drivers. No actual Jira project, progress or engineering measurements are asserted.

| Issue type | Count | Relationship |
|---|---:|---|
| Epic | 10 | One per module |
| Story | 40 | Child of epic; one per lab |
| Task | 40 | Child of same epic; separate relation/link to Story |
| Subtask | 60 | 40 task children plus 20 story children |
| Potential Bug | 20 | Sibling of Story/Task under epic; potential scenario only |

## Sprint and board proposal
Sprint 1 Foundation (LAB01–11), Sprint 2 CI & Kubernetes (LAB12–20), Sprint 3 GitOps & Integration (LAB21–32), Sprint 4 Production Readiness (LAB33–40). Scope is proposed, not a time estimate or a guarantee. Size stories, confirm team capacity, choose dates, and move unfinished issues deliberately.
Board: Backlog → To Do → In Progress → Code Review → QA → Ready for Release → Deployed → Done. Failed CI/review returns to In Progress; failed QA blocks release; incident/rollback moves affected issue to recovery and reopened state by approved workflow.
Definition of Ready: clear business outcome, AC measurable, dependencies/owner/estimate identified, data and budget approved, negative tests identified, no secrets.
Acceptance Criteria: per issue in tracker and detailed lab. Definition of Done: review/merge approved, mandatory checks pass, security evidence attached, environment deployment verified as applicable, docs/runbook/rollback updated, measured validation captured, Product Owner or accountable approver accepts. No live deployment means cloud-specific AC remains open.

## Jira console and import (requires actual tenant)
1. Create disposable Scrum project in approved Jira site. Confirm issue hierarchy, issue types (Epic, Story, Task, Bug, Subtask), permissions, workflows, field availability, board column mapping.
2. Review all planning rows. First test subset in disposable project. Use admin external-system CSV import, e.g. Settings → System → External system import → CSV (UI may differ by project/new importer). Use docs/module10/JIRA-IMPORT-REVIEW.csv: numeric temporary Issue ID, Parent numeric reference, issue type, Summary, Description, Labels. Map IDs to importer Issue ID and Parent relationship, not actual issue keys. Potential bugs excluded from default import (150 rows). Do not import into existing live project without authorization/duplicate check.
3. Verify hierarchy in issues/board, confirm Parent field and Subtask type. Mapping of story–task links, sprints and statuses is a separate reviewed action: source planning IDs retained in descriptions; add link relationship such as relates to, then create four proposed sprints and assign approved items. Do not imply tasks are nested under Stories. Export actual assigned keys into private crosswalk. If tenant CSV importer does not accept this mapping, stop and use supported import tooling/manual creation in sandbox.
4. Validate exact counts and at least one Epic → Story/Task and Story/Task → Subtask, and linked story-task relationship. Test rejection on nonexistent parent in disposable project. Confirm issue permissions and no fake defects created. Optional API: after Jira admin authorizes API integration use official issue create/link endpoints, dedicated least privilege account, never token on CLI history; no API call by capstone.

## KPIs — actual measurements only
Use docs/module10/KPI-EVENTS-TEMPLATE.csv. One unique event ID per row, timezone-aware timestamps; exclusive UTC end, complete period export. Outcomes: deployment success/failed (a production deployment requiring intervention is a failure, determined by release owner); pipeline success/failed (completed runs, cancellation policy documented); recovery restored (one per verified failed deployment restoration); vulnerability verified_fixed. For successful deployment started_at = commit timestamp, completed_at = production deployment completion. Failed deployments counted by classification; recovery started_at = failure detection and completed_at = verified recovery. Pipeline starts at build/run start; remediation starts at verified detection. Use actual measured source records, document aggregation and relation to release IDs, deduplicate before import.
- Deployment frequency: production deployment count / calendar days in period; document whether retries count as separate actual deployments.
- Change lead time: mean commit-to-successful-prod hours (training aggregation; consider median/percentiles separately).
- Change failure rate: failed deployment count / production deployments.
- Failed deployment recovery time: mean detection-to-verified-restoration hours.
- Pipeline success rate: successful/completed runs.
- Build duration: mean pipeline duration in hours (define separately if build-only stage desired).
- Vulnerability remediation time: mean detection-to-verified-remediation hours.
```bash
python3 scripts/engineering_kpis.py docs/module10/KPI-EVENTS-TEMPLATE.csv --start 2026-12-01T00:00:00Z --end 2027-01-01T00:00:00Z
```
Blank/null is unmeasured, not zero or healthy. Workbook has manual count and duration drivers; denominator zero/unknown => blank. Owner validates completeness and records period outside workbook or in signed report. Real event export and Jira actual issue state remain external. Use DORA metrics definitions as reference; no benchmarking or fictional performance values.
