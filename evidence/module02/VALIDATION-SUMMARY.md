# Module 02 — Validation results
2026-12-17 (IST) · Local authoring environment. See raw logs in this folder.

- 67 governance unit-test executions passed: root 9; app 23; GitOps 24; infrastructure 11. Shared source-policy cases executed separately in all three repos.
- 32 events recorded in disposable local Git integration demo. Real Git operations with fictional repo identities: three independent bare repositories, local push hooks rejecting direct main updates and release-tag deletion, two annotated source releases, separate frontend/backend synthetic SHA-256 image references, unchanged digest pair in DEV/QA/PROD simulation, upstream-not-initialized rejection, and historical PROD lock restoration without changing the earlier DEV/QA promotion.
- Local maintainer advances disposable bare refs after policy checks; this is NOT real authentication or peer approval. No real branch protection or Bitbucket pipeline execution verified.
- Optional read-only Bitbucket audit validated against synthetic fixture. Live permissions not obtained. Exact main restrictions are reported; project-level and overlapping rules/actual enforcement remain manually verified.
- Three pipelines parsed as YAML; Python and shell syntax checked; no hosted schema or execution claim.
- M01: 5 backend tests passed; npm ci, TypeScript check and Next.js production build completed. Earlier module evidence retained; no new browser/Docker/cloud smoke run. npm emitted proxy config warnings; backend emitted a Starlette/httpx deprecation warning. These did not fail the checks.
- Release metadata uses fictional digest pairs in demo; registry-reference mode validates syntax only. No real registry, image existence, signature, approval, or actual Jira/PR/build linkage verified. Future module adds registry and runtime validation.
- All release locks in the distributed GitOps source are intentionally uninitialized. Demo results live only in evidence. No deployable Kustomize/Argo configuration or live drift/rollback in M02.
- See docs/module02/TEST-RESULTS.csv, individual lab acceptance criteria, and EXTERNAL-EVIDENCE-CHECKLIST.md. Hosted DoD is not complete until learner evidence exists.
