import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("expenses.db")

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            description TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('income','expense')),
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            notes TEXT DEFAULT ''
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL,
            category TEXT NOT NULL,
            limit_amount REAL NOT NULL CHECK(limit_amount > 0),
            UNIQUE(month, category)
        )""")

def add_transaction(tx_date, description, kind, category, amount, notes=""):
    with connect() as con:
        con.execute("INSERT INTO transactions(date,description,type,category,amount,notes) VALUES(?,?,?,?,?,?)",
                    (tx_date, description, kind, category, amount, notes))

def get_transactions():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT * FROM transactions ORDER BY date DESC, id DESC").fetchall()]

def update_transaction(tx_id, description, amount, category):
    with connect() as con:
        con.execute("UPDATE transactions SET description=?, amount=?, category=? WHERE id=?",
                    (description, amount, category, tx_id))

def delete_transaction(tx_id):
    with connect() as con:
        con.execute("DELETE FROM transactions WHERE id=?", (tx_id,))

def set_budget(month, category, limit_amount):
    with connect() as con:
        con.execute("""INSERT INTO budgets(month,category,limit_amount) VALUES(?,?,?)
        ON CONFLICT(month,category) DO UPDATE SET limit_amount=excluded.limit_amount""",
        (month, category, limit_amount))

def get_budgets():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT month, category, limit_amount AS 'limit' FROM budgets ORDER BY month DESC").fetchall()]
