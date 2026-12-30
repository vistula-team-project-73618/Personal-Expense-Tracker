"""Personal Expense Tracker: Flask routes and input validation."""
import os
import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from flask import Flask, jsonify, render_template, request, g

CATEGORIES = ("Salary", "Other income", "Housing", "Food", "Transport",
              "Shopping", "Entertainment", "Health", "Education", "Other")

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE=os.getenv("DATABASE_PATH", str(Path(app.instance_path) / "expenses.db")))
    if test_config:
        app.config.update(test_config)

    def db():
        if "db" not in g:
            path = app.config["DATABASE"]
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            g.db = sqlite3.connect(path)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(error=None):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    with app.app_context():
        db().executescript("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                amount_cents INTEGER NOT NULL CHECK(amount_cents > 0),
                type TEXT NOT NULL CHECK(type IN ('income','expense')),
                category TEXT NOT NULL,
                date TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS budgets (
                month TEXT PRIMARY KEY,
                amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0)
            );
        """)
        db().commit()

    def money(value, allow_zero=False):
        try:
            number = Decimal(str(value))
            if not number.is_finite() or number < 0 or number > 10000000:
                raise ValueError
            cents = number * 100
            if cents != cents.to_integral_value() or (not allow_zero and cents == 0):
                raise ValueError
            return int(cents)
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("Enter a valid amount with at most two decimal places.")

    def month_value(value):
        try:
            if not isinstance(value, str) or date.fromisoformat(value + "-01").isoformat()[:7] != value:
                raise ValueError
            return value
        except (ValueError, TypeError):
            raise ValueError("Month must be YYYY-MM.")

    def transaction_data(data):
        if not isinstance(data, dict):
            raise ValueError("A JSON object is required.")
        title = data.get("title")
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 100:
            raise ValueError("Title must contain 1–100 characters.")
        kind = data.get("type")
        category = data.get("category")
        if kind not in ("income","expense"):
            raise ValueError("Choose income or expense.")
        if category not in CATEGORIES:
            raise ValueError("Choose a valid category.")
        if kind == "income" and category not in CATEGORIES[:2] or kind == "expense" and category in CATEGORIES[:2]:
            raise ValueError("Category must match the transaction type.")
        try:
            day = date.fromisoformat(data.get("date", ""))
        except (ValueError, TypeError):
            raise ValueError("Choose a valid date (YYYY-MM-DD).")
        return (title.strip(), money(data.get("amount")), kind, category, day.isoformat())

    def error(message, status=400):
        return jsonify(error=message), status

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/api/transactions")
    def list_transactions():
        month = request.args.get("month")
        if month is not None:
            try:
                month_value(month)
            except ValueError as exc:
                return error(str(exc))
            rows = db().execute("SELECT * FROM transactions WHERE substr(date,1,7)=? ORDER BY date DESC,id DESC", (month,))
        else:
            rows = db().execute("SELECT * FROM transactions ORDER BY date DESC,id DESC")
        return jsonify([dict(row) for row in rows])

    @app.get("/api/transactions/<int:transaction_id>")
    def get_transaction(transaction_id):
        row = db().execute("SELECT * FROM transactions WHERE id=?", (transaction_id,)).fetchone()
        return jsonify(dict(row)) if row else error("Transaction not found.", 404)

    @app.post("/api/transactions")
    def add_transaction():
        try:
            values = transaction_data(request.get_json(silent=True))
        except ValueError as exc:
            return error(str(exc))
        cur = db().execute("INSERT INTO transactions(title,amount_cents,type,category,date) VALUES(?,?,?,?,?)", values)
        db().commit()
        return jsonify(id=cur.lastrowid), 201

    @app.put("/api/transactions/<int:transaction_id>")
    def update_transaction(transaction_id):
        try:
            values = transaction_data(request.get_json(silent=True))
        except ValueError as exc:
            return error(str(exc))
        cur = db().execute("UPDATE transactions SET title=?,amount_cents=?,type=?,category=?,date=? WHERE id=?", (*values, transaction_id))
        db().commit()
        return jsonify(id=transaction_id) if cur.rowcount else error("Transaction not found.", 404)

    @app.delete("/api/transactions/<int:transaction_id>")
    def delete_transaction(transaction_id):
        cur = db().execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
        db().commit()
        return ("", 204) if cur.rowcount else error("Transaction not found.", 404)

    @app.get("/api/summary")
    def summary():
        try:
            month = month_value(request.args.get("month"))
        except ValueError as exc:
            return error(str(exc))
        rows = db().execute("SELECT type,SUM(amount_cents) AS total FROM transactions WHERE substr(date,1,7)=? GROUP BY type", (month,)).fetchall()
        totals = {row["type"]: row["total"] for row in rows}
        income, expense = totals.get("income", 0), totals.get("expense", 0)
        categories = db().execute("SELECT category,SUM(amount_cents) AS total FROM transactions WHERE type='expense' AND substr(date,1,7)=? GROUP BY category ORDER BY total DESC", (month,)).fetchall()
        budget = db().execute("SELECT amount_cents FROM budgets WHERE month=?", (month,)).fetchone()
        return jsonify(income=income, expense=expense, balance=income-expense,
                       budget=budget["amount_cents"] if budget else None,
                       categories=[dict(row) for row in categories])

    @app.put("/api/budgets/<month>")
    def set_budget(month):
        try:
            month_value(month)
            data = request.get_json(silent=True)
            if not isinstance(data, dict):
                raise ValueError("A JSON object is required.")
            amount = money(data.get("amount"), allow_zero=True)
        except ValueError as exc:
            return error(str(exc))
        db().execute("INSERT INTO budgets(month,amount_cents) VALUES(?,?) ON CONFLICT(month) DO UPDATE SET amount_cents=excluded.amount_cents", (month, amount))
        db().commit()
        return jsonify(month=month, amount_cents=amount)

    return app

if __name__ == "__main__":
    create_app().run()
