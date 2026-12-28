"""Fixed version. Still a learning app, not production ready."""
import hashlib
import secrets
import sqlite3
import time
from pathlib import Path
from flask import Flask, render_template_string, request
from werkzeug.security import check_password_hash, generate_password_hash
from p5_password_reset.pages import HOME, RESET, pretend_email

DB = Path(__file__).with_name("demo.db")
BASE_URL = "http://127.0.0.1:5008/"  # FIX: fixed address for links
LIFETIME = 15 * 60  # seconds


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def create_app(db_path=DB, mail=pretend_email, now=time.time, pause=lambda: None):
    app = Flask(__name__)

    def query(sql, args=()):
        con = sqlite3.connect(db_path)
        with con:
            rows = con.execute(sql, args).fetchall()
        con.close()
        return rows

    query("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password_hash TEXT)")
    query("CREATE TABLE IF NOT EXISTS tokens (token_hash TEXT, username TEXT, expires REAL)")
    for name in ("alice", "mallory"):
        query("INSERT OR IGNORE INTO users VALUES (?, ?)",
              (name, generate_password_hash(name + "-pass")))

    @app.after_request
    def headers(response):
        response.headers["Referrer-Policy"] = "no-referrer"  # do not leak the link
        return response

    @app.get("/")
    def home():
        return render_template_string(HOME, title="Secure reset")

    @app.post("/login")
    def login():
        rows = query("SELECT password_hash FROM users WHERE username = ?",
                     (request.form.get("username", ""),))
        if rows and check_password_hash(rows[0][0], request.form.get("password", "")):
            return "Welcome!"
        return "Wrong username or password", 401

    @app.post("/forgot")
    def forgot():
        name = request.form.get("username", "")
        if query("SELECT 1 FROM users WHERE username = ?", (name,)):
            token = secrets.token_urlsafe(32)  # FIX: random, cannot be guessed
            query("DELETE FROM tokens WHERE username = ?", (name,))  # old links stop
            # FIX: store only a hash of the token, with an expiry time.
            query("INSERT INTO tokens VALUES (?, ?, ?)", (digest(token), name, now() + LIFETIME))
            mail(name, f"{BASE_URL}reset?token={token}")
        return "If the account exists, a link was sent"  # FIX: same answer for all

    @app.get("/reset")
    def reset_page():
        return render_template_string(RESET, token=request.args.get("token", ""))

    @app.post("/reset")
    def reset():
        key = digest(request.form.get("token", ""))
        password = request.form.get("password", "")
        if len(password) < 10:
            return "Use at least 10 characters", 400
        rows = query("SELECT username, expires FROM tokens WHERE token_hash = ?", (key,))
        if not rows or now() > rows[0][1]:
            return "Invalid or expired link", 400
        name = rows[0][0]  # FIX: the account comes from the token, not the browser
        pause()
        con = sqlite3.connect(db_path)
        with con:  # FIX: use up the token and change the password together
            used = con.execute("DELETE FROM tokens WHERE token_hash = ?", (key,)).rowcount
            if used == 1:
                con.execute("UPDATE users SET password_hash = ? WHERE username = ?",
                            (generate_password_hash(password), name))
        con.close()
        if used != 1:
            return "Invalid or expired link", 400
        return "Password changed"

    return app


if __name__ == "__main__":
    DB.unlink(missing_ok=True)
    create_app().run(host="127.0.0.1", port=5008)
