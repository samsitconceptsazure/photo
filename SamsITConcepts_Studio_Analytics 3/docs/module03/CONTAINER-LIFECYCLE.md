# Container lifecycle — module 03
Scope: isolated synthetic pilot. No Google SSO, Aurora, Bedrock, Databricks, Kubernetes or production deployment yet.

| Component | Build | Runtime | Port | Identity |
|---|---|---|---|---|
| Next.js | npm ci → ESLint, node test, next build, tsc | standalone output + static assets, Node 22 Debian slim | 3000 | UID/GID 1000 |
| FastAPI | download SHA-256 locked runtime wheels; install locked dev dependencies; Ruff + Pytest | venv with runtime wheels, application source, Python 3.12 Debian slim | 8000 | UID/GID 10001 |

Build linux/amd64 only in this milestone; on Apple Silicon enable approved Docker Desktop x86 emulation or use amd64 CI worker. Host tests may run on other platforms, but Python wheel locks are Linux amd64 / CPython 3.12 and intentionally fail on unsupported platforms. The package-lock is npm standard, with dependency integrity. Python direct input requirements remain alongside two fully resolved hash locks. No exact base digest is invented: local Docker defaults are mutable tags; real publication requires explicit approved base manifest digest pins and archives source at Git SHA. Build reproducibility is controlled dependency selection, not a claim of bit-for-bit reproducible builds.

Only browser → loopback UI :3000; server-side UI → api:8000 across isolated Compose backend network. API has no published port and no external route in this local lab. UI also has an edge network. API has no outbound connectivity now; later private AWS architecture adds approved egress. No public API proxy. The UI rejects redirect and unsafe internal URL shapes; only fixed paths are fetched. Never accept user-provided INTERNAL_API_URL. This is a pilot, not production authenticated functionality. Compose uses non-root numeric users, read-only root filesystem, no-new-privileges, dropped capabilities, init, bounded writable tmpfs and controlled shutdown. Next cache tmpfs is disposable; test your Docker engine's tmpfs support. Kubernetes equivalent controls are implemented later.

## Health endpoints
- Original UI /health remains compatible. /health/live and /health/startup report running application. /health/ready checks UI itself; separate /health/dependencies reports 503 when private API unavailable. This avoids cascading UI outage when API is down. No internal hostname or credential in health responses.
- API /health/live, /health/startup, /health/ready, /version and /dashboard preserved. Readiness indicates no database configured; real dependency validation is later. API refuses non-local-demo profile.
- UI /version uses runtime nonsecret build metadata. Runtime APP_VERSION, GIT_COMMIT and BUILD_NUMBER baked from approved source into container ENV and OCI labels, not secrets. The release JSON is authoritative metadata; inspect digest and label independently. NEXT_PUBLIC_* is browser-visible and typically inlined at build, so never put secrets or env-specific values in it. Use server-only INTERNAL_API_URL at runtime; same digest promoted without rebuilding.

## Build and negative validation
From application repo:
    bash scripts/build-images.sh frontend
    bash scripts/build-images.sh backend
    python3 scripts/container_smoke.py --port 13000

Smoke script starts existing images with --no-build in its own disposable Compose project, checks health, actual UIDs, read-only filesystem, no API published port, UI loopback mapping, original dashboard, stops only disposable API and verifies degraded response then recovery. No registry or AWS. Failure returns nonzero; cleanup uses project-local down. Docker unavailable in authoring environment; these commands must be validated on your engine. Local Node/Python tests and standalone server check are separate.

## Lock updates with review
Run only on Linux amd64 CPython 3.12 (or a trusted container), with registry mirror/provenance approved. Use a new temp folder outside Git.
    python -m pip download --only-binary=:all: -r backend/requirements.txt -d /tmp/sia-runtime-wheels
    python -m pip download --only-binary=:all: -r backend/requirements-dev.txt -d /tmp/sia-dev-wheels
    python backend/tools/lock_wheels.py --runtime /tmp/sia-runtime-wheels --dev /tmp/sia-dev-wheels --out /tmp/sia-candidate-locks
Tool requires packaging installed (present in locked dev venv). Review both candidate lock diffs, wheel provenance, transitive versions and vulnerability findings. Re-resolve if runtime wheels differ between dev and runtime; do not replace hashes blindly. Replace locks by reviewed PR; npm changes use npm install with exact version, review package-lock.json and run npm ci. npm install and pip downloads use approved mirrors only. Dev tools never copied into runtime layers. Docker final OS binaries still depend on pinned base; image scanners and SBOM/signing are LAB12–15.
