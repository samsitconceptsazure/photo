import unittest
from decimal import Decimal

from fastapi.testclient import TestClient

from app.main import app


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_probes(self):
        for path in ("/health/live", "/health/startup", "/health/ready"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(self.client.get("/health/ready").json()["database"], "not_configured")

    def test_release_metadata(self):
        body = self.client.get("/version").json()
        self.assertEqual(body["profile"], "local-demo")
        self.assertIn("git_commit", body)
        self.assertIn("build_number", body)

    def test_dashboard_contract(self):
        body = self.client.get("/dashboard").json()
        self.assertEqual(body["data_mode"], "synthetic")
        self.assertEqual(body["order_count"], len(body["orders"]))
        self.assertEqual(Decimal(body["paid_revenue"]), sum(Decimal(o["total"]) for o in body["orders"]))
        self.assertTrue(all(o["id"].startswith("SYN-") for o in body["orders"]))

    def test_read_only(self):
        self.assertEqual(self.client.post("/dashboard", json={}).status_code, 405)

    def test_unknown_route(self):
        self.assertEqual(self.client.get("/secret").status_code, 404)

if __name__ == "__main__":
    unittest.main()
