"""Fixed version. Still a learning app, not production ready."""
import secrets
import time
from flask import Flask, request

NOTES = {1: ("alice", "Alice's private note"), 2: ("bob", "Bob's private note")}


def create_app(now=time.time):
    app = Flask(__name__)
    tokens, hits = {}, {}  # kept in memory to stay simple

    def too_many(key, limit):
        recent = [t for t in hits.get(key, []) if now() - t < 60]
        hits[key] = recent + [now()]
        return len(recent) >= limit

    @app.post("/api/login")
    def login():
        if too_many("login " + request.remote_addr, 5):  # FIX: slow down guessing
            return {"error": "too many tries"}, 429
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return {"error": "send JSON"}, 400
        name = data.get("username")
        if name not in ("alice", "bob") or data.get("password") != name + "-pass":
            return {"error": "wrong login"}, 401
        token = secrets.token_urlsafe(32)  # FIX: one token per user, with expiry
        tokens[token] = (name, now() + 900)
        return {"token": token}

    @app.get("/api/notes/<int:note_id>")
    def note(note_id):
        token = request.headers.get("Authorization", "").removeprefix("Bearer ")
        user, expires = tokens.get(token, (None, 0))
        if now() >= expires:
            return {"error": "no access"}, 401
        if too_many("user " + user, 20):  # FIX: limit requests per user
            return {"error": "slow down"}, 429
        owner, text = NOTES.get(note_id, (None, None))
        if owner != user:  # FIX: only your own data
            return {"error": "not found"}, 404
        return {"note": text}

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5012)
