"""Fixed version: every request checks that the data belongs to you."""
from pathlib import Path

from flask import abort

from ..common import make_base_app


def create_app(db_path):
    app, query, current_user_id = make_base_app(db_path)

    @app.get("/users/<int:user_id>")
    def profile(user_id):
        # FIX 1: you may only open your own profile
        if user_id != current_user_id():
            abort(404)
        rows = query("SELECT id, username, email FROM users WHERE id = ?", (user_id,))
        if not rows:
            abort(404)
        return rows[0]

    @app.get("/orders/<int:order_id>")
    def order(order_id):
        # FIX 2: the owner is part of the database query
        rows = query("SELECT * FROM orders WHERE id = ? AND user_id = ?",
                     (order_id, current_user_id()))
        if not rows:
            abort(404)  # same answer for "missing" and "not yours"
        return rows[0]

    @app.get("/orders")
    def order_list():
        # FIX 3: the user ID comes from the login session, never from the URL
        return {"orders": query("SELECT * FROM orders WHERE user_id = ?",
                                (current_user_id(),))}

    return app


if __name__ == "__main__":
    create_app(Path(__file__).with_name("lab.db")).run(host="127.0.0.1", port=5000)
