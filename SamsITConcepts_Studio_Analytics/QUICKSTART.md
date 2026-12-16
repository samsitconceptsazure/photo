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
