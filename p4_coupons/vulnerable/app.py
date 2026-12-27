"""DELIBERATELY INSECURE. Learning only. NEVER DEPLOY THIS."""
import sqlite3
import time
from pathlib import Path
from flask import Flask, request
from p4_coupons.page import PAGE

DB = Path(__file__).with_name("demo.db")


def create_app(db_path=DB, pause=lambda: time.sleep(1)):
    app = Flask(__name__)

    def query(sql, args=()):
        con = sqlite3.connect(db_path)
        with con:
            rows = con.execute(sql, args).fetchall()
        con.close()
        return rows

    query("CREATE TABLE IF NOT EXISTS used (code TEXT)")

    @app.get("/")
    def home():
        return PAGE.format(title="VULNERABLE shop - never deploy")

    @app.post("/checkout")
    def checkout():
        # BUG (price tampering): the price comes from the browser.
        total = int(request.form["price"])
        code = request.form.get("coupon", "")
        if code:
            if code.upper() != "SAVE100":
                return "Invalid coupon", 400
            # BUG (reuse): "save100" and "SAVE100" count as different here.
            if query("SELECT 1 FROM used WHERE code = ?", (code,)):
                return "Coupon already used", 400
            # BUG (race): other requests pass the check during this gap.
            pause()
            query("INSERT INTO used VALUES (?)", (code,))
            total -= 100
        return f"Order placed. Total: {total}"

    return app


if __name__ == "__main__":
    DB.unlink(missing_ok=True)  # fresh coupon on every start
    create_app().run(host="127.0.0.1", port=5005)
