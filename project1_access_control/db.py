"""Demo database shared by both versions, so only the access checks differ."""
import sqlite3

from werkzeug.security import generate_password_hash


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db


def init_db(path):
    """Reset the database to two users with one order each (fake data)."""
    db = connect(path)
    with db:
        db.executescript("""
            DROP TABLE IF EXISTS orders;
            DROP TABLE IF EXISTS users;
            CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE,
                                password_hash TEXT, email TEXT);
            CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, item TEXT);
        """)
        for user_id, name in ((1, "alice"), (2, "bob")):
            db.execute(
                "INSERT INTO users VALUES (?, ?, ?, ?)",
                (user_id, name, generate_password_hash(f"{name}-pass"),
                 f"{name}@example.com"),
            )
        db.execute("INSERT INTO orders VALUES (101, 1, 'Keyboard')")
        db.execute("INSERT INTO orders VALUES (102, 2, 'Headphones')")
    db.close()
