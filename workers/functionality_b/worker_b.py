# Functionality B - Inventory & Seasonal Availability
# Python job workers for the Camunda 8 process "inventory-seasonal-availability".
# Group 32 - Bristol Regional Food Network - Arda Pekar
#
# AI use: developed with help from an AI assistant (Claude) for structure and
# syntax. Reviewed, run and tested by Arda Pekar.
#
# Each function below handles one service task (job type) in the BPMN diagram.
# Only the variables named in a function's parameters are taken from the process,
# and the returned dictionary is written back to the process as variables.

import asyncio
import logging
from typing import Optional

from dotenv import load_dotenv
from pyzeebe import ZeebeWorker, create_camunda_cloud_channel

import inventory_db as db

load_dotenv()  # reads the Camunda credentials from the .env file
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("worker-b")

DEFAULT_PRODUCT = "demo-product"


# Job type: save-stock  (service task "Save new stock and season")
def save_stock(quantity: int = 0, availableFrom: str = "", availableUntil: str = "",
               productId: str = DEFAULT_PRODUCT) -> dict:
    product = db.save_stock(productId, int(quantity), availableFrom, availableUntil)
    log.info("save-stock: %s -> quantity %s, season %s to %s",
             productId, product["quantity"], availableFrom, availableUntil)
    return {"productId": productId, "stockSaved": True}


# Job type: reduce-stock  (service task "Reduce stock quantity", after a customer order)
def reduce_stock(productId: str = DEFAULT_PRODUCT, orderQuantity: int = 1) -> dict:
    product = db.reduce_stock(productId, int(orderQuantity))
    log.info("reduce-stock: %s -> ordered %s, new quantity %s",
             productId, orderQuantity, product["quantity"])
    return {"productId": productId, "quantity": product["quantity"]}


# Job type: load-product  (service task "Load product details")
# Returns the stock and season dates so the gateways after it can use them.
def load_product(productId: str = DEFAULT_PRODUCT) -> dict:
    product = db.get_product(productId)
    if product is None:
        log.info("load-product: %s not found, treated as out of stock", productId)
        return {"productId": productId, "quantity": 0}
    log.info("load-product: %s -> quantity %s", productId, product["quantity"])
    return {
        "productId": productId,
        "quantity": product["quantity"],
        "availableFrom": product["availableFrom"],
        "availableUntil": product["availableUntil"],
    }


# Job type: find-out-of-season  (service task "Find products out of season", daily timer)
def find_out_of_season() -> dict:
    ids = db.find_out_of_season()
    log.info("find-out-of-season: %s product(s) out of season %s", len(ids), ids)
    return {"outOfSeasonProducts": ids, "outOfSeasonCount": len(ids)}


# Job type: notify-producer-b  (service task "Notify producer") - simulated notification
def notify_producer(productId: str = DEFAULT_PRODUCT, outOfSeasonProducts: Optional[list] = None,
                    quantity: Optional[int] = None) -> dict:
    products = outOfSeasonProducts if outOfSeasonProducts is not None else [productId]
    for pid in products:
        message = f"Product '{pid}' is now unavailable to customers."
        db.add_notification(pid, message)
        log.info("notify-producer: %s", message)
    if not products:
        log.info("notify-producer: no products to report")
    return {"producerNotified": True, "notificationCount": len(products)}


TASKS = {
    "save-stock": save_stock,
    "reduce-stock": reduce_stock,
    "load-product": load_product,
    "find-out-of-season": find_out_of_season,
    "notify-producer-b": notify_producer,
}


async def main():
    # Reads CAMUNDA_CLIENT_ID, CAMUNDA_CLIENT_SECRET, CAMUNDA_CLUSTER_ID and
    # CAMUNDA_CLUSTER_REGION from the environment (.env file).
    channel = create_camunda_cloud_channel()
    worker = ZeebeWorker(channel, name="functionality-b-worker")
    for job_type, function in TASKS.items():
        worker.task(task_type=job_type)(function)
    log.info("Functionality B worker started. Waiting for jobs: %s", ", ".join(TASKS))
    log.info("Press Ctrl+C to stop.")
    await worker.work()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Worker stopped.")