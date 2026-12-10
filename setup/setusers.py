import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = "drivenow.db"

USERS = [
    ("salesrep.one@email.com", "sales123"),
    ("customer.one@email.com", "password123"),
]

with sqlite3.connect(DB_PATH) as conn:
    conn.execute("PRAGMA foreign_keys = ON;")
    cur = conn.cursor()

    for email, raw_password in USERS:
        cur.execute(
            """
            UPDATE User
            SET user_password_hash = ?
            WHERE user_email = ?;
            """,
            (generate_password_hash(raw_password), email),
        )

    conn.commit()

print("Updated password hashes for salesrep.one@email.com and customer.one@email.com.")