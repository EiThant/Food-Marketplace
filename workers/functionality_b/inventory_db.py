"""Shared SQLite product store for the Bristol Regional Food Network.

Functionality A: Product Listing and Validation.
Functionality B: Inventory and Seasonal Availability.
"""

import os
import sqlite3
from datetime import date
from pathlib import Path


# Shared database location
WORKERS_DIR = Path(__file__).resolve().parent.parent

configured_path = os.getenv("PRODUCT_DB_PATH")

DB_PATH = (
    Path(configured_path).expanduser().resolve()
    if configured_path
    else WORKERS_DIR / "products.db"
)


SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    productId           TEXT PRIMARY KEY,
    name                TEXT,
    description         TEXT,
    category            TEXT,
    price               REAL,
    unit                TEXT,
    farmOrigin          TEXT,
    allergens           TEXT,
    harvestDate         TEXT,
    bestBefore          TEXT,
    isOrganic           INTEGER NOT NULL DEFAULT 0,
    certificationNumber TEXT,
    certificationValid  INTEGER,
    status              TEXT NOT NULL DEFAULT 'pending',
    quantity            INTEGER NOT NULL DEFAULT 0,
    availableFrom       TEXT,
    availableUntil      TEXT,
    available           INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS notifications (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    productId TEXT,
    message   TEXT,
    createdAt TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


# Additional columns for migrating the original database
ADDITIONAL_COLUMNS = {
    "description": "TEXT",
    "category": "TEXT",
    "price": "REAL",
    "unit": "TEXT",
    "farmOrigin": "TEXT",
    "allergens": "TEXT",
    "harvestDate": "TEXT",
    "bestBefore": "TEXT",
    "isOrganic": "INTEGER NOT NULL DEFAULT 0",
    "certificationNumber": "TEXT",
    "certificationValid": "INTEGER",
    "status": "TEXT NOT NULL DEFAULT 'pending'",
}


def connect():
    """Connect to the shared database and initialise its schema."""

    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row

    try:
        conn.executescript(SCHEMA)

        # Safely migrate older databases
        conn.execute("BEGIN IMMEDIATE")

        existing_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(products)"
            ).fetchall()
        }

        for column, definition in ADDITIONAL_COLUMNS.items():
            if column not in existing_columns:
                conn.execute(
                    f"ALTER TABLE products "
                    f"ADD COLUMN {column} {definition}"
                )

        conn.commit()
        return conn

    except Exception:
        conn.rollback()
        conn.close()
        raise


def in_season(available_from, available_until, today=None):
    """Check whether a product is currently in season."""

    if not available_from or not available_until:
        return False

    today = today or date.today()

    return (
        date.fromisoformat(available_from)
        <= today
        <= date.fromisoformat(available_until)
    )


def is_available(
    quantity, available_from, available_until, today=None
):
    return quantity > 0 and in_season(
        available_from, available_until, today
    )


def get_product(product_id):
    """Retrieve a product using its unique ID."""

    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM products WHERE productId = ?",
            (product_id,),
        ).fetchone()

        return dict(row) if row else None


# ==========================================
# FUNCTIONALITY A — PRODUCT LISTING
# ==========================================


def create_product(
    product_id,
    name=None,
    description=None,
    category=None,
    price=None,
    unit=None,
    farmOrigin=None,
    allergens=None,
    harvestDate=None,
    bestBefore=None,
    isOrganic=False,
    certificationNumber=None,
    certificationValid=None,
    status="pending",
    quantity=0,
    availableFrom=None,
    availableUntil=None,
):
    """Create a validated product in the shared database."""

    if status not in ("pending", "published", "rejected"):
        raise ValueError(f"Invalid product status: {status}")

    available = int(
        is_available(quantity, availableFrom, availableUntil)
    )

    with connect() as conn:
        conn.execute(
            """
            INSERT INTO products (
                productId,
                name,
                description,
                category,
                price,
                unit,
                farmOrigin,
                allergens,
                harvestDate,
                bestBefore,
                isOrganic,
                certificationNumber,
                certificationValid,
                status,
                quantity,
                availableFrom,
                availableUntil,
                available
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            ON CONFLICT(productId) DO NOTHING
            """,
            (
                product_id,
                name,
                description,
                category,
                price,
                unit,
                farmOrigin,
                allergens,
                harvestDate,
                bestBefore,
                int(isOrganic),
                certificationNumber,
                (
                    int(certificationValid)
                    if certificationValid is not None
                    else None
                ),
                status,
                quantity,
                availableFrom,
                availableUntil,
                available,
            ),
        )

    return get_product(product_id)


def set_status(product_id, status):
    """Update the publication status of an existing product."""

    if status not in ("pending", "published", "rejected"):
        raise ValueError(f"Invalid product status: {status}")

    with connect() as conn:
        result = conn.execute(
            """
            UPDATE products
            SET status = ?
            WHERE productId = ?
            """,
            (status, product_id),
        )

        if result.rowcount == 0:
            raise ValueError(
                f"Product '{product_id}' not found"
            )

    return get_product(product_id)


# ==========================================
# FUNCTIONALITY B — INVENTORY MANAGEMENT
# ==========================================


def save_stock(
    product_id, quantity, available_from, available_until
):
    """Create or update product stock and season dates."""

    available = int(
        is_available(
            quantity, available_from, available_until
        )
    )

    with connect() as conn:
        conn.execute(
            """
            INSERT INTO products (
                productId,
                quantity,
                availableFrom,
                availableUntil,
                available
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(productId) DO UPDATE SET
                quantity = excluded.quantity,
                availableFrom = excluded.availableFrom,
                availableUntil = excluded.availableUntil,
                available = excluded.available
            """,
            (
                product_id,
                quantity,
                available_from,
                available_until,
                available,
            ),
        )

    return get_product(product_id)


def reduce_stock(product_id, order_quantity):
    """Reduce stock without allowing negative quantities."""

    product = get_product(product_id)

    if product is None:
        raise ValueError(
            f"Product '{product_id}' not found"
        )

    new_quantity = max(
        0, product["quantity"] - order_quantity
    )

    available = int(
        is_available(
            new_quantity,
            product["availableFrom"],
            product["availableUntil"],
        )
    )

    with connect() as conn:
        conn.execute(
            """
            UPDATE products
            SET quantity = ?, available = ?
            WHERE productId = ?
            """,
            (new_quantity, available, product_id),
        )

    return get_product(product_id)


def find_out_of_season(today=None):
    """Mark expired seasonal products as unavailable."""

    today = today or date.today()

    with connect() as conn:
        rows = conn.execute(
            """
            SELECT productId
            FROM products
            WHERE available = 1
            AND availableUntil < ?
            """,
            (today.isoformat(),),
        ).fetchall()

        ids = [row["productId"] for row in rows]

        conn.executemany(
            """
            UPDATE products
            SET available = 0
            WHERE productId = ?
            """,
            [(product_id,) for product_id in ids],
        )

        return ids


# ==========================================
# SHARED NOTIFICATIONS
# ==========================================


def add_notification(product_id, message):
    """Store a notification in the database."""

    with connect() as conn:
        conn.execute(
            """
            INSERT INTO notifications (
                productId, message
            )
            VALUES (?, ?)
            """,
            (product_id, message),
        )


# ==========================================
# DATABASE INITIALISATION
# ==========================================


if __name__ == "__main__":
    year = date.today().year

    create_product(
        "demo-product",
        name="Demo apples",
        description="Fresh locally grown apples",
        category="Fruit",
        price=2.50,
        unit="kg",
        farmOrigin="Bristol",
        allergens="None",
        quantity=20,
        availableFrom=f"{year}-01-01",
        availableUntil=f"{year}-12-31",
        status="published",
    )

    print(f"Database ready: {DB_PATH}")
    print(get_product("demo-product"))
