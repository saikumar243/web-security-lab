"""DELIBERATELY INSECURE. Learning only. NEVER DEPLOY THIS."""
import sqlite3
from pathlib import Path
from flask import Flask, request

PAGE = """<h1>VULNERABLE demo - never deploy</h1>
<h2>Login</h2><form method=post action=/login>
<input name=username placeholder=username> <input name=password placeholder=password>
<button>Log in</button></form>
<h2>Guestbook</h2><form method=post action=/comment>
<input name=text size=50> <button>Post</button></form><ul>{comments}</ul>
<h2>Order</h2><form method=post action=/order>
Quantity <input name=quantity> <button>Order</button></form>"""


def create_app(db_path=Path(__file__).with_name("demo.db")):
    app = Flask(__name__)

    def query(sql, args=()):
        con = sqlite3.connect(db_path)
        with con:
            rows = con.execute(sql, args).fetchall()
        con.close()
        return rows

    query("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
    query("CREATE TABLE IF NOT EXISTS comments (text TEXT)")
    query("INSERT OR IGNORE INTO users VALUES ('admin', 'demo-pass-123')")

    @app.get("/")
    def home():
        # BUG (XSS): stored text goes into the HTML unescaped.
        items = "".join(f"<li>{t}</li>" for (t,) in query("SELECT text FROM comments"))
        return PAGE.format(comments=items)

    @app.post("/login")
    def login():
        name = request.form.get("username", "")
        password = request.form.get("password", "")
        # BUG (SQL injection): user input becomes part of the SQL command.
        rows = query(f"SELECT username FROM users WHERE username='{name}' AND password='{password}'")
        return ("Welcome!", 200) if rows else ("Wrong username or password", 401)

    @app.post("/comment")
    def comment():
        query("INSERT INTO comments VALUES (?)", (request.form.get("text", ""),))
        return "Saved. <a href=/>Back</a>"

    @app.post("/order")
    def order():
        # BUG: trusts the input. "abc" crashes it, -5 is accepted.
        quantity = int(request.form["quantity"])
        return f"Total: {quantity * 100}"

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5001)  # this computer only
