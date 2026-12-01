"""Simulated shared product store for the Bristol Regional Food Network.

A small SQLite database that the Python job workers read from and write to.
Functionality A creates products here; Functionality B updates their stock
and seasonal availability. Column names follow the group's agreed names:
availableFrom / availableUntil.

Run "python inventory_db.py" to create the database with one demo product.
"""

import os
import sqlite3
from datetime import date

DB_PATH = os.getenv(
    "PRODUCT_DB_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "products.db")
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    productId      TEXT PRIMARY KEY,
    name           TEXT,
    quantity       INTEGER NOT NULL DEFAULT 0,
    availableFrom  TEXT,
    availableUntil TEXT,
    available      INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS notifications (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    productId TEXT,
    message   TEXT,
    createdAt TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def in_season(available_from, available_until, today=None):
    """True if today is between the season start and end dates (inclusive)."""
    if not available_from or not available_until:
        return False
    today = today or date.today()
    return date.fromisoformat(available_from) <= today <= date.fromisoformat(available_until)


def is_available(quantity, available_from, available_until, today=None):
    return quantity > 0 and in_season(available_from, available_until, today)


def get_product(product_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM products WHERE productId = ?", (product_id,)).fetchone()
    return dict(row) if row else None


def save_stock(product_id, quantity, available_from, available_until):
    """Create or update a product's stock and season dates."""
    available = int(is_available(quantity, available_from, available_until))
    with connect() as conn:
        conn.execute(
            """INSERT INTO products (productId, quantity, availableFrom, availableUntil, available)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(productId) DO UPDATE SET
                   quantity = excluded.quantity,
                   availableFrom = excluded.availableFrom,
                   availableUntil = excluded.availableUntil,
                   available = excluded.available""",
            (product_id, quantity, available_from, available_until, available),
        )
    return get_product(product_id)


def reduce_stock(product_id, order_quantity):
    """Reduce stock after a confirmed order. Stock never goes below zero."""
    product = get_product(product_id)
    if product is None:
        raise ValueError(f"Product '{product_id}' not found")
    new_quantity = max(0, product["quantity"] - order_quantity)
    available = int(is_available(new_quantity, product["availableFrom"], product["availableUntil"]))
    with connect() as conn:
        conn.execute(
            "UPDATE products SET quantity = ?, available = ? WHERE productId = ?",
            (new_quantity, available, product_id),
        )
    return get_product(product_id)


def find_out_of_season(today=None):
    """Find available products whose season has ended and mark them unavailable."""
    today = today or date.today()
    with connect() as conn:
        rows = conn.execute(
            "SELECT productId FROM products WHERE available = 1 AND availableUntil < ?",
            (today.isoformat(),),
        ).fetchall()
        ids = [row["productId"] for row in rows]
        conn.executemany("UPDATE products SET available = 0 WHERE productId = ?", [(i,) for i in ids])
    return ids


def add_notification(product_id, message):
    with connect() as conn:
        conn.execute(
            "INSERT INTO notifications (productId, message) VALUES (?, ?)", (product_id, message)
        )


if __name__ == "__main__":
    year = date.today().year
    save_stock("demo-product", 20, f"{year}-01-01", f"{year}-12-31")
    with connect() as conn:
        conn.execute("UPDATE products SET name = 'Demo apples' WHERE productId = 'demo-product'")
    print(f"Database ready: {DB_PATH}")
    print(get_product("demo-product"))
