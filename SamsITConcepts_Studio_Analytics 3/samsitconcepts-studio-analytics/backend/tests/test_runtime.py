import os
import subprocess
import sys
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


def test_release_runtime_metadata():
    with patch.dict(os.environ, {"APP_VERSION": "1.2.3", "GIT_COMMIT": "a" * 40, "BUILD_NUMBER": "45"}):
        body = TestClient(app).get("/version").json()
        assert body["version"] == "1.2.3"
        assert body["git_commit"] == "a" * 40
        assert body["build_number"] == "45"


def test_invalid_profile_rejected():
    env = {**os.environ, "APP_PROFILE": "production"}
    result = subprocess.run([sys.executable, "-c", "import app.main"], env=env, capture_output=True, text=True)
    assert result.returncode != 0
    assert "authentication is not implemented" in result.stderr


def test_api_readiness_and_no_interactive_docs():
    client = TestClient(app)
    assert client.get("/health/ready").json()["status"] == "ready"
    assert client.get("/docs").status_code == 404
    assert client.get("/redoc").status_code == 404
