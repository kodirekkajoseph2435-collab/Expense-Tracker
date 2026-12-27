import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect

app = Flask(__name__)
DB = "expenses.db"


def query(sql, values=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    with con:
        rows = con.execute(sql, values).fetchall()
    con.close()
    return rows


query("""CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    spent_on TEXT NOT NULL)""")


@app.route("/")
def index():
    expenses = query("SELECT * FROM expenses ORDER BY spent_on DESC, id DESC")
    total = sum(e["amount"] for e in expenses)
    return render_template("index.html", expenses=expenses, total=total,
                           today=date.today().isoformat())


@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"].strip()
    amount = request.form.get("amount", type=float)
    if title and amount and amount > 0:
        query("INSERT INTO expenses (title, amount, category, spent_on) VALUES (?, ?, ?, ?)",
              (title, amount, request.form["category"], request.form["spent_on"]))
    return redirect("/")


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete(expense_id):
    query("DELETE FROM expenses WHERE id = ?", (expense_id,))
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
