# LAB 39 — Jira Agile Delivery and CI/CD Engineering KPIs
**EP-10 / US-039 / TASK-039** • Product Owner, Scrum lead, SRE, Release Manager • 2–4h.
## Hands-on
1. Review [AGILE-DELIVERY](../module10/AGILE-DELIVERY.md). Open DELIVERY-TRACKER.xlsx in Excel; all 170 items are proposed scope, not current project status. Use Python build_delivery_backlog.py to regenerate CSV planning list from matrix.
2. Verify count formula, parent relationship and linked Story; separate 20 potential bugs from actual defects. For Jira cloud follow CSV review import and mapping steps, use disposable Scrum project and authorize before creating records. Board statuses and four sprints in manual.
3. Review Acceptance Criteria per issue, Definition of Ready and Definition of Done; set actual Jira roles and ownership only after agreement.
4. Fill actual KPI event template only from reviewed exports; run engineering_kpis.py with UTC window as documented. Test synthetic events via root unit test. Workbook input test 1 failure / 4 deploys gives 25%; clear afterwards. Empty data => blank, negative/reversed duration rejected.
5. Capture redacted import export/crosswalk, sprint/board screenshots, issue relationship, actual metric definitions and period report. Do not report potential bug as confirmed or simulated KPI as actual.

## Acceptance Criteria
10/40/40/60/20 plan, 150 import-review rows excluding potential bugs, valid hierarchy, four sprints, 8 board statuses and 7 defined KPIs. Missing data blank.
## Definition of Done
Workbook and CSV reviewed, disposable Jira mapping and actual baseline measurements approved, backlog and ownership accepted. Local workbook and fixture computation verified; tenant and actual KPIs pending.
