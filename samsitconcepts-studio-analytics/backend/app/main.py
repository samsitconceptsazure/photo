"""Synthetic training application with opt-in AWS secure DEV mode."""
import os
import time
from contextlib import asynccontextmanager
from datetime import date
from decimal import Decimal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.integrations import Integrations, settings_from_env
from app.oidc import InvalidClaims
from app.secure_runtime import Runtime, SecurityError, Settings
from app.telemetry import emit

ORDERS = (
    ("SYN-1001", "Portrait session", "2026-12-01", "125.00"),
    ("SYN-1002", "Wedding album", "2026-12-04", "245.00"),
    ("SYN-1003", "Studio rental", "2026-12-06", "98.00"),
    ("SYN-1004", "Product photography", "2026-12-08", "180.00"),
    ("SYN-1005", "Portrait session", "2026-12-12", "125.00"),
)


def create_app(profile=None, runtime=None):
    profile = profile or os.environ.get("APP_PROFILE", "local-demo")
    if profile not in ("local-demo", "aws-secure"):
        raise RuntimeError("Unsupported profile: authentication is not implemented for this profile")
    secure = profile == "aws-secure"
    settings = Settings.from_env() if secure and runtime is None else None

    @asynccontextmanager
    async def lifespan(app):
        if secure and app.state.runtime is None:
            app.state.runtime = Runtime(settings)
        if secure and os.environ.get("M08_INTEGRATIONS"):
            app.state.integrations = Integrations(app.state.runtime, settings_from_env(app.state.runtime))
        try:
            yield
        finally:
            if app.state.integrations is not None:
                app.state.integrations.close()
            if secure and app.state.runtime is not None:
                app.state.runtime.close()

    app = FastAPI(title="SamsITConcepts Studio Analytics Pilot", version="0.1.0",
                  docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.state.runtime = runtime
    app.state.integrations = None

    @app.middleware("http")
    async def safe_headers(request, call_next):
        started = time.monotonic()
        status = "5xx"
        try:
            response = await call_next(request)
            status = str(response.status_code // 100) + "xx"
        finally:
            emit("request", request.url.path, status, time.monotonic()-started,
                 request.headers.get("traceparent", ""))
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        return response

    @app.get("/health/live")
    def live():
        return {"status": "ok"}

    @app.get("/health/startup")
    def startup():
        return {"status": "ok"}

    @app.get("/health/ready")
    def readiness():
        if secure:
            try:
                if not app.state.runtime.readiness():
                    raise RuntimeError("dependency unavailable")
            except Exception:
                return JSONResponse({"status": "not_ready", "profile": profile, "database": "unavailable"}, 503)
        return {"status": "ready", "profile": profile, "database": "verified" if secure else "not_configured"}

    @app.get("/version")
    def version():
        return {"version": os.getenv("APP_VERSION", "0.1.0"),
                "git_commit": os.getenv("GIT_COMMIT", "local-untracked"),
                "build_number": os.getenv("BUILD_NUMBER", "local"), "profile": profile}

    def authorize(request: Request):
        if secure:
            tokens = request.headers.getlist("x-amzn-oidc-data")
            if len(tokens) != 1 or not tokens[0] or len(tokens[0]) > 16384:
                raise HTTPException(401, "Authentication required")
            try:
                if not app.state.runtime.authorize(tokens[0]):
                    raise SecurityError("denied")
            except InvalidClaims:
                raise HTTPException(401, "Invalid identity") from None
            except SecurityError:
                raise HTTPException(403, "Access denied") from None
            except Exception:
                raise HTTPException(503, "Authorization unavailable") from None
    @app.get("/integrations/aurora")
    def aurora_summary(request: Request):
        if not secure:
            raise HTTPException(404, "Integration disabled")
        authorize(request)
        integrations = app.state.integrations
        if integrations is None or not integrations.enabled("aurora"):
            raise HTTPException(404, "Integration disabled")
        try:
            return integrations.run("aurora")
        except Exception:
            raise HTTPException(503, "Integration unavailable") from None

    @app.get("/dashboard")
    def dashboard(request: Request):
        authorize(request)
        total = sum((Decimal(row[3]) for row in ORDERS), Decimal("0.00"))
        return {
            "data_mode": "synthetic",
            "currency": "USD",
            "order_count": len(ORDERS),
            "paid_revenue": str(total),
            "orders": [
                {"id": order, "product": product, "date": date.fromisoformat(day).isoformat(), "total": value}
                for order, product, day, value in ORDERS
            ],
        }

    return app


app = create_app()
