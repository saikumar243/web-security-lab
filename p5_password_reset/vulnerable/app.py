"""DELIBERATELY INSECURE. Learning only. NEVER DEPLOY THIS."""
import hashlib
import sqlite3
from pathlib import Path
from flask import Flask, render_template_string, request
from p5_password_reset.pages import HOME, RESET, pretend_email

DB = Path(__file__).with_name("demo.db")


def create_app(db_path=DB, mail=pretend_email):
    app = Flask(__name__)

    def query(sql, args=()):
        con = sqlite3.connect(db_path)
        with con:
            rows = con.execute(sql, args).fetchall()
        con.close()
        return rows

    query("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
    query("CREATE TABLE IF NOT EXISTS tokens (token TEXT, username TEXT)")
    for name in ("alice", "mallory"):
        query("INSERT OR IGNORE INTO users VALUES (?, ?)", (name, name + "-pass"))

    @app.get("/")
    def home():
        return render_template_string(HOME, title="VULNERABLE reset - never deploy")

    @app.post("/login")
    def login():
        args = (request.form.get("username"), request.form.get("password"))
        if query("SELECT 1 FROM users WHERE username = ? AND password = ?", args):
            return "Welcome!"
        return "Wrong username or password", 401

    @app.post("/forgot")
    def forgot():
        name = request.form.get("username", "")
        if not query("SELECT 1 FROM users WHERE username = ?", (name,)):
            return "No such user", 404  # BUG: reveals who has an account
        token = hashlib.md5(name.encode()).hexdigest()  # BUG: guessable
        query("INSERT INTO tokens VALUES (?, ?)", (token, name))
        # BUG: the link's address comes from the request, so it can be faked.
        mail(name, f"{request.host_url}reset?token={token}")
        return "Check your email"

    @app.get("/reset")
    def reset_page():
        token = request.args.get("token", "")
        rows = query("SELECT username FROM tokens WHERE token = ?", (token,))
        return render_template_string(RESET, token=token, username=rows[0][0] if rows else "")

    @app.post("/reset")
    def reset():
        token = request.form.get("token", "")
        if not query("SELECT 1 FROM tokens WHERE token = ?", (token,)):
            return "Invalid link", 400
        # BUG: changes whichever account the browser names.
        # BUG: the token never expires and works again and again.
        query("UPDATE users SET password = ? WHERE username = ?",
              (request.form.get("password", ""), request.form.get("username", "")))
        return "Password changed"

    return app


if __name__ == "__main__":
    DB.unlink(missing_ok=True)
    create_app().run(host="127.0.0.1", port=5007)
