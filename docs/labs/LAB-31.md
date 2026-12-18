# LAB 31 — Databricks SQL Warehouse
**Epic EP-08 / US-031 / TASK-031.** Data engineer and QA, 2–3 hours.
## Scenario
Use a dedicated sandbox Unity Catalog catalog mirroring conceptual dpf_reporting Silver and Gold layers, not actual customer datasets. Fixed query results: three synthetic order rows, two daily rows, total 468 (data owner validates amount; adapter validates counts).
## Procedures
1. Data owner creates catalog/schemas and synthetic tables using app/databricks/seed.sql in Databricks SQL Editor; review collision guard and permissions. Warehouse UI obtains actual approved warehouse ID; configure auto-stop and budget.
2. Assign dedicated SQL service principal workspace access, warehouse CAN USE, USE CATALOG/SCHEMA and SELECT only on specified tables. Store OAuth M2M credential JSON in exact AWS Secrets Manager secret; no token/password in Git. Follow [runbook](../module08/OPERATOR-RUNBOOK.md) section 2. Verify outbound DNS/TLS and allowlist; no assumed PrivateLink.
3. Run backend pytest -k databricks and -k dbx; actual HTTP MockTransport verifies token shape and fixed SQL contract; rejects failure, truncation, wrong counts, redirect and invalid creds. No live Databricks call.
4. Enable exact references in reviewed profile and run databricks-sql operator probe. Observe SQL Warehouse query history and counts; compare fixture; verify unapproved DML/other schema denied with safe approved isolated test. Statement timeout CANCEL, no polling external links, no raw rows returned.
## Acceptance criteria
Exact workspace/warehouse/catalog, M2M OAuth, distinct SQL principal, fixed read-only bounded query, correct results, error/timeout handling and secret rotation.
## Definition of Done
Unit contract tests, approved data grants and actual query/denial evidence, warehouse usage monitoring, sanitized release-linked records and cleanup.
