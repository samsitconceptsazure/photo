# Local foundation pilot
No AWS permissions needed. Use your own workstation, Python 3.12 and Node.js 22 (verify Next and React peers before installing). Docker optional.

Start in the extracted capstone folder. Do not use production or company credentials. This pilot is intentionally local-only, read-only and unauthenticated.

Terminal A:
```sh
cd samsitconcepts-studio-analytics/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Terminal B (from extracted capstone root):
```sh
curl -fsS http://127.0.0.1:8000/health/live
curl -fsS http://127.0.0.1:8000/health/ready
curl -fsS http://127.0.0.1:8000/dashboard
curl -fsS http://127.0.0.1:8000/version
cd samsitconcepts-studio-analytics/frontend
npm ci
npm run typecheck
npm run dev
```
Open http://127.0.0.1:3000. The UI should show five synthetic orders with $773 aggregate sales, and API status. Stop backend to check UI failure handling, then restart it. If dependencies are unavailable or incompatible, capture log and do not proceed until resolved. The generated and verified package-lock.json is included. Commit it and use npm ci. Check dependencies/advisories before running or sharing the code.

Alternative container test (Docker build not verified here):
```sh
cd samsitconcepts-studio-analytics
docker compose up --build
# browser: http://127.0.0.1:3000
docker compose down
```
API has no published host port in Compose. The browser only connects to Next.js; Next.js fetches from the internal Compose API service. Standalone development binds the backend to loopback for diagnostics.

Expected results are not test receipts. We ran backend unit/contract checks with installed dependencies in the authoring environment; see evidence/backend-tests.txt. npm ci, TypeScript, production build and local HTTP UI-to-API/outage smoke passed; see evidence/. Browser visual checks blocked (browser binary unavailable); Docker/cloud not verified. No persistence, Google login, integrations or authorization in this release. Do not deploy publicly.

Reproducible HTTP checks from capstone root, with UI running:
```sh
python3 samsitconcepts-studio-analytics/scripts/smoke_local.py
# Stop backend while keeping frontend running:
python3 samsitconcepts-studio-analytics/scripts/smoke_local.py --backend-down
```
The test only permits loopback HTTP URLs. Restart backend afterward.

## Module 02: run local repository governance

From capstone root, Python 3.12 and Git:

```sh
bash scripts/run_module02_tests.sh
python3 scripts/bootstrap_repositories.py
python3 scripts/demo_module02.py --out ../my-module02-evidence
```

The bootstrap command above is a dry run. The demo works in disposable Git repositories, not your actual repository history. Read LAB05–08 before creating or pushing a real private Bitbucket repository. Use EXTERNAL-EVIDENCE-CHECKLIST.md under docs/module02 to track real workspace checks. Release digests are fictional in the demonstration; never deploy them. The three GitOps release locks ship uninitialized, and no Argo CD deployment is configured yet.

## Module 03: host checks and container labs
Use Linux amd64 CPython 3.12 and Node 22 for host lock validation. On Mac/ARM use approved amd64 Docker emulation or workstation. From capstone root:
    bash scripts/run_module03_tests.sh
For Docker-enabled workstation, from application repo:
    bash scripts/build-images.sh all
    python3 scripts/container_smoke.py --port 13000
This builds both independent images and then tests existing images; no AWS request. Docker unavailable in authoring environment. LAB11 requires explicit sandbox account approval: see docs/module03/ECR-RUNBOOK.md. No production account, no automatic cloud changes. Run Terraform provider tests and approved plan before actual apply. Publication is plan-only unless explicit sandbox execution confirmation. Do not bypass tests/scans.
