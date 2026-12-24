"""Fixed version of the demo. Still a learning app, not production ready."""
import re
import sqlite3
from pathlib import Path
from flask import Flask, render_template_string, request
from werkzeug.security import check_password_hash, generate_password_hash

PAGE = """<h1>Secure demo</h1>
<h2>Login</h2><form method=post action=/login>
<input name=username placeholder=username> <input name=password placeholder=password>
<button>Log in</button></form>
<h2>Guestbook</h2><form method=post action=/comment>
<input name=text size=50 maxlength=200> <button>Post</button></form>
<ul>{% for text in comments %}<li>{{ text }}</li>{% endfor %}</ul>
<h2>Order</h2><form method=post action=/order>
Quantity <input name=quantity> <button>Order</button></form>"""


def create_app(db_path=Path(__file__).with_name("demo.db")):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # reject huge requests

    def query(sql, args=()):
        con = sqlite3.connect(db_path)
        with con:
            rows = con.execute(sql, args).fetchall()
        con.close()
        return rows

    query("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password_hash TEXT)")
    query("CREATE TABLE IF NOT EXISTS comments (text TEXT)")
    query("INSERT OR IGNORE INTO users VALUES (?, ?)",
          ("admin", generate_password_hash("demo-pass-123")))

    @app.after_request
    def headers(response):
        # Second layer against XSS: the browser may not run any script here.
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'none'"
        return response

    @app.get("/")
    def home():
        # FIX (XSS): {{ }} in the template escapes the text.
        comments = [t for (t,) in query("SELECT text FROM comments")]
        return render_template_string(PAGE, comments=comments)

    @app.post("/login")
    def login():
        name = request.form.get("username", "")
        password = request.form.get("password", "")
        # FIX (SQL injection): ? sends input as data, never as SQL.
        rows = query("SELECT password_hash FROM users WHERE username = ?", (name,))
        if rows and check_password_hash(rows[0][0], password):
            return "Welcome!"
        return "Wrong username or password", 401

    @app.post("/comment")
    def comment():
        text = request.form.get("text", "").strip()
        if not 1 <= len(text) <= 200:  # FIX: length limit
            return "Comment must be 1 to 200 characters", 400
        query("INSERT INTO comments VALUES (?)", (text,))
        return "Saved. <a href=/>Back</a>"

    @app.post("/order")
    def order():
        raw = request.form.get("quantity", "")
        # FIX: allow only what we expect (a whole number from 1 to 10).
        if not re.fullmatch(r"[0-9]{1,2}", raw) or not 1 <= int(raw) <= 10:
            return "Quantity must be a whole number from 1 to 10", 400
        return f"Total: {int(raw) * 100}"

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5002)
