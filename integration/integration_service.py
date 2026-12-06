import sys
from datetime import date
from integration_config import WORKER_B_DIR

sys.path.insert(0, str(WORKER_B_DIR))

import inventory_db as db


def validate_product(product_id):
    if not isinstance(product_id, str) or not product_id.strip():
        raise ValueError("Product ID is required.")

    product = db.get_product(product_id)

    if product is None:
        raise ValueError("Product does not exist.")

    if product["status"] != "published":
        raise ValueError("Product has not been published.")

    return product


def update_stock(product_id, quantity, available_from, available_until):
    validate_product(product_id)

    if type(quantity) is not int or quantity < 0:
        raise ValueError("Quantity must be a non-negative integer.")

    start = date.fromisoformat(available_from)
    end = date.fromisoformat(available_until)

    if end <= start:
        raise ValueError("End date must be after start date.")

    return db.save_stock(
        product_id,
        quantity,
        available_from,
        available_until
    )


def process_order(product_id, order_quantity):
    product = validate_product(product_id)

    if type(order_quantity) is not int or order_quantity <= 0:
        raise ValueError("Order quantity must be a positive integer.")

    if order_quantity > product["quantity"]:
        raise ValueError("Insufficient stock.")

    return db.reduce_stock(product_id, order_quantity)