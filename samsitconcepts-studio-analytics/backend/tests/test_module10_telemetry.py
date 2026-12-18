import contextlib
import io
import json
import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import create_app
from app.telemetry import emit


class TelemetryTests(unittest.TestCase):
    def test_disabled(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            emit("request", "/dashboard", "2xx", 0.2, env={})
        self.assertEqual(out.getvalue(), "")

    def test_redaction(self):
        out = io.StringIO()
        env = {
            "M10_TELEMETRY": "true",
            "M10_ENV": "local",
            "GIT_COMMIT": "a" * 40,
            "M10_IMAGE_DIGEST": "sha256:" + "b" * 64,
            "APP_VERSION": "secret-value",
        }
        with contextlib.redirect_stdout(out):
            emit("integration", "secret-path", "error", 0.2, "secret-trace", env)
        self.assertNotIn("secret", out.getvalue())
        row = json.loads(out.getvalue())
        self.assertEqual(row["IntegrationErrors"], 1)
        self.assertEqual(row["_aws"]["CloudWatchMetrics"][0]["Dimensions"], [["Environment", "Service", "Dependency"]])

    def test_request_and_correlation(self):
        out = io.StringIO()
        with (
            patch.dict(os.environ, {"M10_TELEMETRY": "true", "M10_ENV": "local"}),
            contextlib.redirect_stdout(out),
            TestClient(create_app("local-demo")) as c,
        ):
            self.assertEqual(
                c.get(
                    "/dashboard?secret=hidden",
                    headers={"traceparent": "00-" + "a" * 32 + "-" + "b" * 16 + "-00", "Authorization": "secret-value"},
                ).status_code,
                200,
            )
            self.assertEqual(c.get("/unknown-secret").status_code, 404)
        rows = [json.loads(x) for x in out.getvalue().splitlines()]
        self.assertEqual(rows[0]["trace_id"], "a" * 32)
        self.assertEqual(rows[1]["operation"], "other")
        self.assertNotIn("secret", out.getvalue())
