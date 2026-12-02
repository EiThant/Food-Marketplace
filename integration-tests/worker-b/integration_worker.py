import asyncio
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pyzeebe import ZeebeWorker, create_camunda_cloud_channel


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

WORKER_A_DIR = PROJECT_ROOT / "worker-a"
WORKER_B_DIR = PROJECT_ROOT / "workers" / "functionality_b"
DATABASE_PATH = PROJECT_ROOT / "workers" / "products.db"

TEST_PRODUCT_ID = "P-4503599683602783"


# Load existing Camunda credentials
load_dotenv(WORKER_A_DIR / ".env")

# Ensure both workers use the same database
os.environ["PRODUCT_DB_PATH"] = str(DATABASE_PATH)

# Import Arda's original worker functions
sys.path.insert(0, str(WORKER_B_DIR))

import inventory_db as db

from worker_b import (
    save_stock,
    reduce_stock,
    load_product,
    notify_producer,
)


# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    datefmt="%H:%M:%S"
)

log = logging.getLogger("worker-b-integration")


# Protect unrelated products
def validate_product(productId):
    if productId != TEST_PRODUCT_ID:
        raise ValueError("Unexpected integration test product ID.")

    product = db.get_product(productId)

    if product is None:
        raise ValueError("Test product does not exist.")

    if product["status"] != "published":
        raise ValueError("Test product is not published.")

    return product


# Isolated job handlers
def test_save_stock(
    productId: str,
    quantity: int,
    availableFrom: str,
    availableUntil: str
) -> dict:

    validate_product(productId)

    return save_stock(
        productId=productId,
        quantity=quantity,
        availableFrom=availableFrom,
        availableUntil=availableUntil
    )


def test_reduce_stock(
    productId: str,
    orderQuantity: int
) -> dict:

    product = validate_product(productId)

    if orderQuantity != 20:
        raise ValueError("Expected test order of 20 units.")

    if product["quantity"] != 80:
        raise ValueError(
            "Expected initial quantity of 80. "
            "Stopping to prevent duplicate stock reduction."
        )

    return reduce_stock(
        productId=productId,
        orderQuantity=orderQuantity
    )


def test_load_product(productId: str) -> dict:

    validate_product(productId)

    return load_product(productId=productId)


def test_notify_producer(productId: str) -> dict:

    validate_product(productId)

    return notify_producer(productId=productId)


# Register isolated job types
TASKS = {
    "brfn-group32-test-save-stock": test_save_stock,
    "brfn-group32-test-reduce-stock": test_reduce_stock,
    "brfn-group32-test-load-product": test_load_product,
    "brfn-group32-test-notify-producer-b": test_notify_producer,
}


async def main():

    channel = create_camunda_cloud_channel()

    worker = ZeebeWorker(
        channel,
        name="brfn-group32-worker-b-integration-test"
    )

    for job_type, handler in TASKS.items():
        worker.task(task_type=job_type)(handler)

    log.info("Worker B integration test started.")
    log.info("Database: %s", DATABASE_PATH)
    log.info("Test product: %s", TEST_PRODUCT_ID)

    for job_type in TASKS:
        log.info("Listening for: %s", job_type)

    await worker.work()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Integration test worker stopped.")