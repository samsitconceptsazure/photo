# LAB 32 — Databricks AI Gateway and LLM validation
**Epic EP-08 / US-032 / TASK-032.** AI/DevSecOps/QA, 2–3 hours.
## Scenario
Validate separate approved Databricks chat-compatible model serving endpoint through AI Gateway where enabled. Bedrock is a distinct model path; no routing/fallback assumption. Fixed synthetic prompt, max 128 generated tokens, bounded text response, no tools or external user data.
## Procedures
1. Workspace owner reviews Serving > endpoint > configuration/Permissions and AI Gateway options (where supported: approved guardrails, rate limits, usage tracking). Select exact endpoint and workspace; do not create provider resources without approval. Confirm cost, retention and approved egress.
2. Separate AI SP workspace access and CAN QUERY only on exact endpoint. Store OAuth credential in separate approved secret. LLM_BASE_URL is derived from approved workspace /serving-endpoints; arbitrary URLs prohibited. See runbook section 2.
3. Run actual local mocked HTTP/OAuth tests in backend pytest tests/test_module08.py -k 'dbx or databricks'; positive text, invalid creds, wrong endpoint, redirect, malformed and failed responses rejected. 
4. Operator invokes databricks-ai once from authorized API pod (runbook section 4), record sanitized result and serving metrics. No raw tokens or prompts. No automatic retry on throttling or timeout; use approved budgets and gateway quotas. CLI returns status only; adapter validates actual text but no user-facing inference proxy until internal TLS, distributed quota, and authorization decisions. 
5. Confirm other endpoints and unauthorized principal denied using safe sandbox test; no routing to Bedrock on failure. CloudWatch/Databricks cross-service telemetry expanded in LAB37.
## Acceptance criteria
Validated allowlisted endpoint, separate OAuth credential, exact LLM_BASE_URL, rate and timeout controls, valid response or fail closed, no embedded secrets/no private data.
## Definition of Done
Local tests + owner sign-off, actual endpoint availability/auth/inference/failure evidence, approved cost and usage monitoring, security review. Public inference workflow and live tests pending.
