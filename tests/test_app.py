import tempfile
import unittest
from pathlib import Path
from app import create_app

class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.config = {"TESTING": True, "DATABASE": str(Path(self.temp.name) / "test.db")}
        self.app = create_app(self.config)
        self.client = self.app.test_client()
        self.payload = {"title":"Groceries","type":"expense","amount":"25.50","category":"Food","date":"2026-12-30"}

    def tearDown(self):
        self.temp.cleanup()

    def add(self, **changes):
        return self.client.post("/api/transactions", json={**self.payload, **changes})

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Expense Tracker", response.data)

    def test_crud(self):
        response = self.add()
        self.assertEqual(response.status_code, 201)
        transaction_id = response.json["id"]
        path = f"/api/transactions/{transaction_id}"
        self.assertEqual(self.client.get(path).json["amount_cents"], 2550)
        self.assertEqual(self.client.put(path, json={**self.payload, "title":"Lunch", "amount":"30.00"}).status_code, 200)
        self.assertEqual(self.client.get(path).json["title"], "Lunch")
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_persistence(self):
        self.add()
        restarted = create_app(self.config).test_client()
        self.assertEqual(len(restarted.get("/api/transactions").json), 1)

    def test_month_filter(self):
        self.add()
        self.add(date="2027-01-01")
        self.assertEqual(len(self.client.get("/api/transactions?month=2026-12").json), 1)
        self.assertEqual(self.client.get("/api/transactions?month=invalid").status_code, 400)

    def test_summary_and_budget(self):
        self.add()
        self.add(type="income", category="Salary", amount="100.00")
        self.assertEqual(self.client.put("/api/budgets/2026-12", json={"amount":"50"}).status_code, 200)
        summary = self.client.get("/api/summary?month=2026-12").json
        self.assertEqual((summary["income"],summary["expense"],summary["balance"], summary["budget"]), (10000,2550,7450,5000))
        self.assertEqual(summary["categories"], [{"category":"Food","total":2550}])

    def test_invalid_transactions(self):
        for changes in ({"amount":"-1"}, {"amount":"0"}, {"amount":"1.234"}, {"amount":"NaN"}, {"title":" "}, {"date":"2026-02-30"}, {"category":"Salary"}, {"type":"unknown"}):
            with self.subTest(changes=changes):
                self.assertEqual(self.add(**changes).status_code, 400)
        self.assertEqual(self.client.post("/api/transactions", json=[]).status_code, 400)

    def test_missing_transaction(self):
        self.assertEqual(self.client.put("/api/transactions/999", json=self.payload).status_code, 404)
        self.assertEqual(self.client.delete("/api/transactions/999").status_code, 404)

    def test_invalid_budget(self):
        self.assertEqual(self.client.put("/api/budgets/invalid", json={"amount":"100"}).status_code, 400)
        self.assertEqual(self.client.put("/api/budgets/2026-12", json={"amount":"-10"}).status_code, 400)

    def test_budget_update(self):
        self.client.put("/api/budgets/2026-12", json={"amount": "50"})
        self.client.put("/api/budgets/2026-12", json={"amount": "80"})
        summary = self.client.get("/api/summary?month=2026-12").json
        self.assertEqual(summary["budget"], 8000)
      
    def test_sql_parameterization(self):
        result = self.add(title="Lunch'); DROP TABLE transactions;--")
        self.assertEqual(result.status_code, 201)
        self.assertEqual(len(self.client.get("/api/transactions").json), 1)

if __name__ == "__main__":
    unittest.main()
