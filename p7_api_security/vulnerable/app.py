"""DELIBERATELY INSECURE. Learning only. NEVER DEPLOY THIS."""
from flask import Flask, request

APP_KEY = "mobile-secret-123"  # BUG: shipped inside the mobile app, so anyone can extract it
NOTES = {1: ("alice", "Alice's private note"), 2: ("bob", "Bob's private note")}


def create_app():
    app = Flask(__name__)

    @app.post("/api/login")
    def login():
        data = request.get_json()
        # BUG: unlimited password guesses.
        if data["password"] != data["username"] + "-pass":
            return {"error": "wrong login"}, 401
        return {"token": APP_KEY}

    @app.get("/api/notes/<int:note_id>")
    def note(note_id):
        # BUG: checks only the shared app key, not who you are.
        if request.headers.get("Authorization") != f"Bearer {APP_KEY}":
            return {"error": "no access"}, 401
        return {"note": NOTES[note_id][1]}

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5011)
