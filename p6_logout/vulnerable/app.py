"""DELIBERATELY INSECURE. Learning only. NEVER DEPLOY THIS."""
import secrets
from flask import Flask, request, session

PAGE = """<h1>VULNERABLE logout - never deploy</h1>
<form method=post action=/login><input name=password value=alice-pass><button>Log in as alice</button></form>
<form method=post action=/logout><button>Log out</button></form>
<a href=/me>My account</a>"""


def create_app():
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)

    @app.get("/")
    def home():
        return PAGE

    @app.post("/login")
    def login():
        if request.form.get("password") != "alice-pass":
            return "Wrong password", 401
        session["user"] = "alice"  # BUG: the whole login lives inside the cookie
        return "Logged in. <a href=/>Back</a>"

    @app.get("/me")
    def me():
        if "user" not in session:
            return "Please log in", 401
        return "Private page of alice"

    @app.post("/logout")
    def logout():
        session.clear()  # BUG: only this browser forgets; copied cookies still work
        return "Logged out. <a href=/>Back</a>"

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5009)
