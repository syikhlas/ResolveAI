import tempfile
import unittest
from fastapi.testclient import TestClient
from app.main import create_app


class TicketTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = directory.name + "/test.db"
        self.client = TestClient(create_app(self.path))
        self.addCleanup(self.client.close)
        self.data = {"subject": "Return", "description": "Can I return my laptop?"}

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_lifecycle(self):
        response = self.client.post("/tickets", json=self.data)
        self.assertEqual(response.status_code, 201)
        ticket = response.json()
        url = f"/tickets/{ticket['id']}"
        self.assertEqual(self.client.get("/tickets").json(), [ticket])
        updated = self.client.put(url, json={**self.data, "status": "closed"})
        self.assertEqual(updated.json()["status"], "closed")
        with TestClient(create_app(self.path)) as restarted:
            self.assertEqual(restarted.get(url).json(), updated.json())
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_invalid_input(self):
        for change in [{"subject": " "}, {"status": "unknown"}]:
            response = self.client.post("/tickets", json={**self.data, **change})
            self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.get("/tickets?limit=101").status_code, 422)

    def test_missing_ticket(self):
        self.assertEqual(self.client.put("/tickets/99", json=self.data).status_code, 404)
        self.assertEqual(self.client.delete("/tickets/99").status_code, 404)
