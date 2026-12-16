# LAB 09 — Next.js production container lifecycle
Module 03 · INF-09 · EP-03 / US-009 / TASK-009 (proposed)

## Business scenario
Ship a repeatable UI image independent of the API. Keep server-only configuration and maintain the existing five-order synthetic dashboard. The UI is unauthenticated today and must not be exposed publicly. Target Next.js standalone server in private EKS app subnet later; local Docker loopback only.

![Container data path](../diagrams/m03-containers.png)

## Prerequisites
LAB01–08; Git/Python for evidence tools, Node 22 (>=22.13), npm, Docker Engine/Compose v2 (Linux amd64 or configured emulation), 5 GB free space, approved registry/base image source. No cloud account necessary for LAB09. Check Docker licensing and workstation requirements. Do not configure AWS credentials.

## Implementation files
Application frontend/ Dockerfile, .dockerignore allowlist, package.json/package-lock.json, eslint.config.mjs, tests/runtime.test.mjs, lib/runtime.mjs + types, health routes and version route. Multi-stage: deps npm ci → build lint, unit test, next production build and TypeScript → standalone runtime with non-root UID 1000 and only build output/static/public. Build secrets prohibited; pinned base required for actual publication LAB11. Default local base tag may change. No user-provided network target; fixed server-side path allowlist. Next config retains standalone output.

## CLI procedure
From application repo:
    cd frontend
    npm ci
    npm run lint
    npm test
    npm run build
    npm run typecheck
    cd ..
    bash scripts/build-images.sh frontend
    docker image inspect studio-analytics-frontend:local --format '{{json .Config.User}} {{json .Config.ExposedPorts}}'
    docker image ls studio-analytics-frontend
Expected Config.User "1000:1000", port 3000. Image size actual inspect (do not invent an MB target). Inspect history privately; confirm no secrets or build credentials. Build backend after LAB10 then:
    docker compose up --build -d --wait
    curl -fsS http://127.0.0.1:3000/health
    curl -fsS http://127.0.0.1:3000/health/live
    curl -fsS http://127.0.0.1:3000/health/startup
    curl -fsS http://127.0.0.1:3000/health/ready
    curl -fsS http://127.0.0.1:3000/version
    curl -fsS http://127.0.0.1:3000/health/dependencies
Browse http://127.0.0.1:3000; expected USD 773.00 and five orders, internal API connected. Stop API only in owned Compose project:
    docker compose stop api
    curl -i http://127.0.0.1:3000/health/dependencies
    curl -fsS http://127.0.0.1:3000/health/ready
Expect 503 dependency degraded; UI readiness remains 200, dashboard shows API unavailable. Restart:
    docker compose start api
Wait for health, refresh. For exact-image smoke test without rebuilding:
    docker compose down
    python3 scripts/container_smoke.py --port 13000
Do not run multiple demos on same port.

## Docker Desktop console
Images → studio-analytics-frontend:local: inspect size/config and history. Containers → Compose project; inspect UI, startup/health status, logs and Ports column. Browser open loopback port only. No AWS console required. If native Linux CLI, commands above are equivalent. Never click publish to registry from Docker Desktop.

## Positive/negative tests and evidence
| ID | Test | Expected | Evidence |
|---|---|---|---|
| 09-P1 | Clean npm ci/lint/test/build/typecheck | all exit 0 | local logs |
| 09-P2 | runtime origin and data from private API | five orders, 773.00 | node tests and actual UI smoke |
| 09-P3 | UI probes, version, UID | ready; 1000; metadata | container inspect, curl |
| 09-N1 | invalid origin, user creds/path or redirect | rejects, no request forwarding | Node test |
| 09-N2 | API stopped | 503 dependency, UI stays available | smoke script |
| 09-N3 | use different runtime INTERNAL_API_URL | error dashboard, no secret exposed | Docker smoke or controlled local override |
| 09-N4 | create temporary invalid lock or lint change in disposable copy | npm ci/lint/Docker build fails | exit/log, restore copy |
| 09-N5 | host connect to API published port | no port binding; direct connection refused if port free | inspect API (LAB10) |

## Acceptance criteria
- Reproducible package-lock install; no production secrets; runtime contains standalone output, not full source dev dependency tree.
- Separate UI image non-root and port 3000, private API path only; health routes and original data preserved.
- Bad build/test blocks image; degraded UI and recovery verified.
- App lock and source committed through LAB06; actual image digest/size/health evidence attached.

## Definition of Done
Local npm/lint/testing and standalone assembly validated; real Docker build and smoke must pass on learner system. Record Docker Engine/version/platform, image ID, base digest if used, size, user, health, negative test receipts and PR review. No cloud push. Evidence target evidence/module03; authoring logs are separate from learner evidence. Module 04 adds comprehensive scan and signature controls.

## Troubleshooting, cost and cleanup
If npm ci fails, check registry access and lock compatibility; do not use --force or legacy peer bypass. Check Node version; run same linux/amd64 base. On port conflict set UI_PORT=13000, verify loopback; check docker compose logs ui api and DNS from UI; no public API mapping. Read-only root error: inspect tmpfs permissions and Next cache location, don't run as root. Cost $0 incremental AWS if offline; machine/license separate. docker compose down; optionally docker image rm exact UI lab tag after approval. See docs/module03/CONTAINER-LIFECYCLE.md.
