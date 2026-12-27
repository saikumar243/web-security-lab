"""Fixed version. Still a learning app, not production ready."""
import sqlite3
import time
from pathlib import Path
from flask import Flask, request
from p4_coupons.page import PAGE

DB = Path(__file__).with_name("demo.db")
PRICES = {"headphones": 1000}  # prices live on the server


def create_app(db_path=DB, pause=lambda: time.sleep(1)):
    app = Flask(__name__)

    def run(sql, args=()):
        con = sqlite3.connect(db_path)
        with con:
            cursor = con.execute(sql, args)
            result = cursor.fetchall(), cursor.rowcount
        con.close()
        return result

    run("CREATE TABLE IF NOT EXISTS coupons (code TEXT PRIMARY KEY, discount INTEGER, used INTEGER)")
    run("INSERT OR IGNORE INTO coupons VALUES ('SAVE100', 100, 0)")

    @app.get("/")
    def home():
        return PAGE.format(title="Secure shop")

    @app.post("/checkout")
    def checkout():
        product = request.form.get("product", "")
        if product not in PRICES:
            return "Unknown product", 400
        total = PRICES[product]  # FIX: ignore any price sent by the browser
        code = request.form.get("coupon", "").strip().upper()  # accept any spelling of the same coupon
        if code:
            rows, _ = run("SELECT discount, used FROM coupons WHERE code = ?", (code,))
            if not rows:
                return "Invalid coupon", 400
            discount, used = rows[0]
            if used:
                return "Coupon already used", 400
            pause()  # same gap as the vulnerable app
            # FIX (race): check and mark in ONE statement. Only one request wins.
            _, changed = run("UPDATE coupons SET used = 1 WHERE code = ? AND used = 0", (code,))
            if changed != 1:
                return "Coupon already used", 400
            total -= discount
        return f"Order placed. Total: {total}"

    return app


if __name__ == "__main__":
    DB.unlink(missing_ok=True)
    create_app().run(host="127.0.0.1", port=5006)
