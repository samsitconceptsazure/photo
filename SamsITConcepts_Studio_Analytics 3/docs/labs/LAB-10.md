# LAB 10 — FastAPI production container lifecycle
Module 03 · INF-10 · EP-03 / US-010 / TASK-010 (proposed)

## Objective
Build a minimal runtime FastAPI container using pinned Python 3.12 Debian slim, exact SHA256 wheel locks, Ruff and Pytest gates, Uvicorn on 8000, UID 10001. Keep synthetic API read-only and completely private in Compose. Target namespace api later. No AWS IAM, external service or real user data yet.

![Private application container architecture](../diagrams/m03-containers.png)

## Prerequisites
LAB09, Linux amd64 CPython 3.12 or approved emulation, Docker/Compose, trusted package source, venv. Application already has endpoints /health/live, /health/startup, /health/ready and /version; preserve contract. New tests verify metadata, non-local profile rejection and disabled interactive docs. Host-only startup binds loopback; production container binds container interface, not public host.

## Implementation
backend/Dockerfile separate wheels, verify, deps and runtime stages. Verify tests and Ruff run; copying app from verify enforces stage dependency. Hash-locked binary runtime wheels installed offline into venv, only venv and app copied to final runtime, not wheelhouse or dev tools. requirements.txt/requirements-dev.txt direct inputs; requirements.lock/requirements-dev.lock full binary hash locks. .dockerignore allowlist excludes hidden secrets/cache; .venv outside Docker context. pyproject.toml Ruff/Pytest settings and tools/lock_wheels.py candidate regeneration.

## CLI procedures
From application repository:
    cd backend
    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install --only-binary=:all: --require-hashes -r requirements-dev.lock
    python -m pip check
    python -m ruff check app tests
    python -m pytest -q
    deactivate
    cd ..
    bash scripts/build-images.sh backend
    docker image inspect studio-analytics-backend:local --format '{{json .Config.User}} {{json .Config.ExposedPorts}}'
    docker compose up -d --wait
    docker compose ps
    docker compose exec -T api python -c "import os; print(os.getuid())"
    docker compose exec -T api python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/health/live').read().decode())"
    docker compose exec -T api python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/health/startup').read().decode())"
    docker compose exec -T api python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/health/ready').read().decode())"
    docker compose exec -T api python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/version').read().decode())"
Expected UID 10001, API ready database not_configured, no host port. Check:
    docker inspect "$(docker compose ps -q api)" --format '{{json .HostConfig.PortBindings}}'
Expected empty or null. Do not map 8000 to host for testing; use docker exec. API backend network internal (no external egress); Next SSR sends approved requests. Run script:
    docker compose down
    python3 scripts/container_smoke.py --port 13000

## Console procedure (Docker Desktop)
Images → backend image: verify config UID/port, runtime size/history, no dev secret layers. Containers → lab project → api: healthy, no published port; Exec tab can run Python curl-equivalent. UI port only localhost. For CLI-only environments use exact commands. AWS console not used in LAB10.

## Positive/negative test matrix
| ID | Test | Expected |
|---|---|---|
| 10-P1 | pip install locked dev dependencies and pip check | pass |
| 10-P2 | Ruff + Pytest | exit 0; 8 functional tests |
| 10-P3 | Docker build and health, UID | image healthy, 10001 |
| 10-P4 | UI calls private DNS api:8000 | 773.00 dashboard |
| 10-N1 | Alter one wheel hash in copied lock, install in fresh isolated venv | pip error, no release |
| 10-N2 | APP_PROFILE=production in disposable container | application exits, still no auth bypass |
| 10-N3 | POST /dashboard, unknown route | 405 and 404 respectively |
| 10-N4 | check API host port binding | no binding; if free localhost:8000 refused |
| 10-N5 | launch stopped API during UI | UI degraded 503, restores after API starts |
For invalid profile: docker run --rm --network none -e APP_PROFILE=production studio-analytics-backend:local (no published ports). For hash negative use copied lock and venv with wheel cache/install, never modify committed lock.

## Acceptance criteria
Exact Linux amd64 CPython 3.12 wheel hashes validate, dev dependency closure matches runtime lock, test failure prevents runtime image, non-root execution. No public port or credentials; readiness does not imply DB configured. Image size/digest/hardening inspected and tests pass.

## Definition of Done
Reviewed dependency inputs/locks and Dockerfile, positive and negative receipts, actual Docker build and Compose smoke on learner workstation. Authoring environment has verified eight backend tests and hash lock installation; Docker not installed. No runtime cloud integration. Preserve release metadata, screenshots, Docker engine version and cleanup evidence; do not include secrets.

## Troubleshooting & cleanup
Unsupported arm64 lock: use linux/amd64 build emulation or approved distinct lock generated from target environment. Hash mismatch: investigate supply-chain provenance, never disable hash verification. Dependencies only use supported binary wheels; use approved mirror. API 503: check app logs and private DNS. Local cost no AWS; docker compose down and remove exact local backend tag only if no other user needs it.
