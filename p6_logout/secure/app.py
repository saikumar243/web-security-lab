"""Fixed version. Still a learning app, not production ready."""
import hashlib
import secrets
import sqlite3
import time
from pathlib import Path
from flask import Flask, request

PAGE = """<h1>Secure logout</h1>
<form method=post action=/login><input name=password value=alice-pass><button>Log in as alice</button></form>
<form method=post action=/logout><button>Log out</button></form>
<a href=/me>My account</a>"""


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def create_app(db_path=Path(__file__).with_name("demo.db"), now=time.time):
    app = Flask(__name__)

    def query(sql, args=()):
        con = sqlite3.connect(db_path)
        with con:
            rows = con.execute(sql, args).fetchall()
        con.close()
        return rows

    query("CREATE TABLE IF NOT EXISTS sessions (hash TEXT PRIMARY KEY, expires REAL)")

    def current():
        return digest(request.cookies.get("sid", ""))

    @app.get("/")
    def home():
        return PAGE

    @app.post("/login")
    def login():
        if request.form.get("password") != "alice-pass":
            return "Wrong password", 401
        token = secrets.token_urlsafe(32)
        # FIX: the server keeps the list of active logins (15 minutes each).
        query("DELETE FROM sessions WHERE hash = ?", (current(),))
        query("INSERT INTO sessions VALUES (?, ?)", (digest(token), now() + 900))
        response = app.make_response("Logged in. <a href=/>Back</a>")
        response.set_cookie("sid", token, httponly=True, samesite="Lax", max_age=900)
        return response

    @app.get("/me")
    def me():
        rows = query("SELECT expires FROM sessions WHERE hash = ?", (current(),))
        if not rows or now() >= rows[0][0]:
            return "Please log in", 401
        return "Private page of alice"

    @app.post("/logout")
    def logout():
        query("DELETE FROM sessions WHERE hash = ?", (current(),))  # FIX: really ended
        response = app.make_response("Logged out. <a href=/>Back</a>")
        response.delete_cookie("sid")
        return response

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5010)
