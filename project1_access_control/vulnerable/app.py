"""DELIBERATELY INSECURE. NEVER DEPLOY THIS. For learning only."""
from pathlib import Path

from flask import abort, request

from ..common import make_base_app


def create_app(db_path):
    app, query, current_user_id = make_base_app(db_path)

    @app.get("/users/<int:user_id>")
    def profile(user_id):
        current_user_id()  # checks WHO you are, but not WHAT you may see
        # BUG: returns whichever user the URL asks for
        rows = query("SELECT id, username, email FROM users WHERE id = ?", (user_id,))
        if not rows:
            abort(404)
        return rows[0]

    @app.get("/orders/<int:order_id>")
    def order(order_id):
        current_user_id()
        # BUG: never checks who owns the order
        rows = query("SELECT * FROM orders WHERE id = ?", (order_id,))
        if not rows:
            abort(404)
        return rows[0]

    @app.get("/orders")
    def order_list():
        me = current_user_id()
        # BUG: trusts an ID sent by the browser: /orders?user_id=2
        wanted = request.args.get("user_id", me)
        return {"orders": query("SELECT * FROM orders WHERE user_id = ?", (wanted,))}

    return app


if __name__ == "__main__":
    create_app(Path(__file__).with_name("lab.db")).run(host="127.0.0.1", port=5000)
