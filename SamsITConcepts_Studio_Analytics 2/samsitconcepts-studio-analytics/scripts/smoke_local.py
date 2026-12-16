"""Local-only HTTP smoke assertions for the pilot when both services are running."""
import argparse
import urllib.request
from urllib.parse import urlparse

parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://127.0.0.1:3000")
parser.add_argument("--backend-down", action="store_true", help="Expect controlled frontend error")
args = parser.parse_args()
url = urlparse(args.url)
if url.scheme != "http" or url.hostname not in ("127.0.0.1", "localhost", "::1") or url.path not in ("", "/"):
    parser.error("Only loopback HTTP base URLs are permitted in milestone 01")
def get(path):
    with urllib.request.urlopen(args.url.rstrip("/") + path, timeout=6) as response:
        if response.status != 200:
            raise AssertionError(f"{path} returned {response.status}")
        return response.read().decode()
assert '"status":"ok"' in get("/health")
page = get("/")
if args.backend_down:
    assert "API unavailable" in page, "Expected controlled API outage"
    print("PASS controlled UI outage")
else:
    assert all(v in page for v in ("API connected", "SYN-1001", "$773.00")), "Unexpected dashboard HTML"
    print("PASS UI healthy + internal API synthetic totals")
