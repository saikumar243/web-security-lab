"""Login code shared by both versions."""
import secrets
from contextlib import closing

from flask import Flask, abort, redirect, request, session
from werkzeug.security import check_password_hash

from .db import connect, init_db

LOGIN_PAGE = """
<h1>Login</h1>
<form method="post" action="/login">
  <input name="username" placeholder="username">
  <input name="password" type="password" placeholder="password">
  <button>Log in</button>
</form>
"""


def make_base_app(db_path):
    init_db(db_path)
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)  # signs the login cookie
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    def query(sql, args=()):
        with closing(connect(db_path)) as db:
            return [dict(row) for row in db.execute(sql, args)]

    def current_user_id():
        if "user_id" not in session:
            abort(401)  # not logged in
        return session["user_id"]

    @app.get("/")
    def home():
        return LOGIN_PAGE

    @app.post("/login")
    def login():
        rows = query("SELECT * FROM users WHERE username = ?",
                     (request.form.get("username", ""),))
        password = request.form.get("password", "")
        if not rows or not check_password_hash(rows[0]["password_hash"], password):
            abort(401)
        session.clear()
        session["user_id"] = rows[0]["id"]
        return redirect(f"/users/{rows[0]['id']}")

    return app, query, current_user_id
