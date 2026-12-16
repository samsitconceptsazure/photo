"""Milestone 01: read-only, synthetic-data foundation service; not for public deployment."""
import os
from datetime import date
from decimal import Decimal

from fastapi import FastAPI

PROFILE = os.environ.get("APP_PROFILE", "local-demo")
if PROFILE != "local-demo":
    raise RuntimeError("Milestone 01 supports only isolated local-demo; authentication is not implemented")
app = FastAPI(title="SamsITConcepts Studio Analytics Pilot", version="0.1.0", docs_url=None, redoc_url=None)

ORDERS = (
    ("SYN-1001", "Portrait session", "2026-12-01", "125.00"),
    ("SYN-1002", "Wedding album", "2026-12-04", "245.00"),
    ("SYN-1003", "Studio rental", "2026-12-06", "98.00"),
    ("SYN-1004", "Product photography", "2026-12-08", "180.00"),
    ("SYN-1005", "Portrait session", "2026-12-12", "125.00"),
)

@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/startup")
def startup():
    return {"status": "ok"}

@app.get("/health/ready")
def readiness():
    # This milestone has no external dependencies. Later labs add DB readiness.
    return {"status": "ready", "profile": PROFILE, "database": "not_configured"}

@app.get("/version")
def version():
    return {
        "version": os.getenv("APP_VERSION", "0.1.0"),
        "git_commit": os.getenv("GIT_COMMIT", "local-untracked"),
        "build_number": os.getenv("BUILD_NUMBER", "local"),
        "profile": PROFILE,
    }

@app.get("/dashboard")
def dashboard():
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
