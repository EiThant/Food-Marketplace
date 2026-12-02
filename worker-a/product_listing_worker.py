import time
import requests
import sys
import os
import sqlite3

from datetime import date
from pathlib import Path
from camunda_connection import get_base_url, get_headers


# ==========================================
# SHARED DATABASE CONNECTION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATABASE_MODULE_PATH = (
    PROJECT_ROOT / "workers" / "functionality_b"
)

sys.path.insert(0, str(DATABASE_MODULE_PATH))

os.environ["PRODUCT_DB_PATH"] = str(
    PROJECT_ROOT / "workers" / "products.db"
)

import inventory_db as db


# ==========================================
# JOB 1: CHECK MANDATORY FIELDS
# ==========================================

def check_mandatory_fields(variables):
    required_fields = [
        "productName",
        "price",
        "quantity",
        "category",
        "availabilityStart",
        "availabilityEnd",
        "farmOrigin",
        "allergens"
    ]

    if variables.get("organicClaimed") is True:
        required_fields.append("organicCertificateNumber")

    missing_fields = []

    for field in required_fields:
        value = variables.get(field)

        if value is None or (
            isinstance(value, str) and not value.strip()
        ):
            missing_fields.append(field)

    return {
        "mandatoryFieldsComplete": len(missing_fields) == 0,
        "missingFields": missing_fields
    }


# ==========================================
# JOB 2: VALIDATE PRICE AND QUANTITY
# ==========================================

def validate_price_quantity(variables):
    price = variables.get("price")
    quantity = variables.get("quantity")

    try:
        price_valid = (
            not isinstance(price, bool)
            and 0 < float(price) < float("inf")
        )
    except (ValueError, TypeError, OverflowError):
        price_valid = False

    try:
        quantity_number = float(quantity)

        quantity_valid = (
            not isinstance(quantity, bool)
            and quantity_number > 0
            and quantity_number.is_integer()
        )
    except (ValueError, TypeError, OverflowError):
        quantity_valid = False

    return {
        "priceValid": price_valid,
        "quantityValid": quantity_valid,
        "priceQuantityValid": price_valid and quantity_valid
    }


# ==========================================
# JOB 3: VALIDATE AVAILABILITY DATES
# ==========================================

def validate_availability_dates(variables):
    start = variables.get("availabilityStart")
    end = variables.get("availabilityEnd")

    try:
        start_date = date.fromisoformat(start)
        end_date = date.fromisoformat(end)

        dates_valid = start_date <= end_date

    except (ValueError, TypeError):
        dates_valid = False

    return {
        "availabilityDatesValid": dates_valid
    }


# ==========================================
# JOB 4: CHECK FOOD INFORMATION
# ==========================================

def check_food_information(variables):
    farm_origin = variables.get("farmOrigin")
    allergens = variables.get("allergens")
    harvest = variables.get("harvestDate")
    best_before = variables.get("bestBeforeDate")

    errors = []

    # Check farm origin
    if not isinstance(farm_origin, str) or not farm_origin.strip():
        errors.append("Farm origin is required.")

    # Check allergen information
    if not isinstance(allergens, str) or not allergens.strip():
        errors.append("Allergen information is required.")

    harvest_date = None
    best_before_date = None

    # Validate optional harvest date
    if harvest is not None and harvest != "":
        try:
            harvest_date = date.fromisoformat(harvest)
        except (ValueError, TypeError):
            errors.append("Invalid harvest date.")

    # Validate optional best-before date
    if best_before is not None and best_before != "":
        try:
            best_before_date = date.fromisoformat(best_before)
        except (ValueError, TypeError):
            errors.append("Invalid best-before date.")

    # Check chronological order
    if harvest_date is not None and best_before_date is not None:
        if best_before_date < harvest_date:
            errors.append(
                "Best-before date cannot be earlier than harvest date."
            )

    return {
        "foodInformationAcceptable": len(errors) == 0,
        "foodInformationErrors": errors
    }


# ==========================================
# JOB 5: SAVE VALIDATED PRODUCT
# ==========================================

def save_validated_product(variables, process_instance_key):

    if not process_instance_key:
        raise ValueError("Missing Camunda process instance key.")

    # Stable ID prevents duplicate products during job retries
    product_id = f"P-{process_instance_key}"

    organic_claimed = variables.get("organicClaimed") is True

    product = db.create_product(
        product_id=product_id,

        name=variables["productName"],

        description=variables.get(
            "productDescription",
            variables.get("description")
        ),

        category=variables["category"],

        price=float(variables["price"]),

        unit=variables.get("unit"),

        farmOrigin=variables["farmOrigin"],

        allergens=variables["allergens"],

        harvestDate=variables.get("harvestDate") or None,

        bestBefore=variables.get("bestBeforeDate") or None,

        isOrganic=organic_claimed,

        certificationNumber=(
            variables.get("organicCertificateNumber")
            if organic_claimed
            else None
        ),

        certificationValid=(
            variables.get("certificationValid")
            if organic_claimed
            else None
        ),

        status="pending",

        quantity=int(float(variables["quantity"])),

        availableFrom=variables["availabilityStart"],

        availableUntil=variables["availabilityEnd"]
    )

    if product is None:
        raise RuntimeError("Product was not saved to the database.")

    print("\nProduct saved to SQLite database.")
    print("Product ID:", product_id)
    print("Product name:", product["name"])
    print("Product status:", product["status"])
    print("Database path:", db.DB_PATH)

    return {
        "productId": product_id,
        "productSaved": True
    }


# ==========================================
# JOB 6: PUBLISH PRODUCT LISTING
# ==========================================

def publish_product_listing(variables):

    product_id = variables.get("productId")

    if not product_id:
        raise ValueError("Missing product ID.")

    existing_product = db.get_product(product_id)

    if existing_product is None:
        raise ValueError(
            f"Product '{product_id}' not found in the database."
        )

    product = db.set_status(product_id, "published")

    if product is None or product["status"] != "published":
        raise RuntimeError("Product publication failed.")

    print("\nProduct listing published successfully.")
    print("Product ID:", product_id)
    print("Product name:", product["name"])
    print("Product status:", product["status"])
    print("Database path:", db.DB_PATH)

    return {
        "productId": product_id,
        "productPublished": True,
        "productStatus": "published"
    }


# ==========================================
# JOB 7: NOTIFY PRODUCER OF PUBLICATION
# ==========================================

def notify_producer_publication(variables):

    product_id = variables.get("productId")

    if not product_id:
        raise ValueError("Missing product ID.")

    # Retrieve the published product
    product = db.get_product(product_id)

    if product is None:
        raise ValueError(
            f"Product '{product_id}' not found in the database."
        )

    # Ensure the product has actually been published
    if product["status"] != "published":
        raise ValueError(
            "Cannot notify producer before product publication."
        )

    message = (
        f"Your product '{product['name']}' has been "
        "successfully published on the Bristol Regional "
        "Food Network marketplace."
    )

    # Store the notification only once.
    # An atomic database operation prevents duplicates
    # if Camunda retries the same publication job.
    with db.connect() as conn:

        conn.execute(
            """
            INSERT INTO notifications (productId, message)
            SELECT ?, ?
            WHERE NOT EXISTS (
                SELECT 1
                FROM notifications
                WHERE productId = ?
                AND message = ?
            )
            """,
            (
                product_id,
                message,
                product_id,
                message
            )
        )

    print("\nPublication notification recorded successfully.")
    print("Product ID:", product_id)
    print("Product name:", product["name"])
    print("Notification:", message)
    print("Database path:", db.DB_PATH)

    return {
        "productId": product_id,
        "notificationRecorded": True,
        "notificationMessage": message
    }


# ==========================================
# JOBS 8–10: ORGANIC CERTIFICATION
# ==========================================

REQUEST_MESSAGE = "BRFNGroup32CertificationVerificationRequested"
RESULT_MESSAGE = "BRFNGroup32CertificationResultReceived"

# Fictional registry for coursework demonstration only.
CERTIFICATION_REGISTRY = {
    "ORG-001": "valid",
    "ORG-002": "valid",
    "ORG-003": "expired",
}


def publish_message(name, correlation_key, message_id, variables):
    response = requests.post(
        f"{get_base_url()}/messages/publication",
        headers=get_headers(),
        json={
            "name": name,
            "correlationKey": correlation_key,
            "messageId": message_id,
            "timeToLive": 300000,
            "variables": variables,
        },
        timeout=30,
    )
    response.raise_for_status()

def request_certification_verification(variables, job):
    product_id = f"P-{job['processInstanceKey']}"
    request_id = f"V-{job['jobKey']}"

    certificate = variables.get("organicCertificateNumber")

    if not isinstance(certificate, str) or not certificate.strip():
        raise ValueError("Missing organic certificate number.")

    certificate = certificate.strip()

    # Controlled timeout simulation for testing only.
    if (
        os.getenv("BRFN_TIMEOUT_TEST") == "1"
        and certificate.upper() == "ORG-TIMEOUT"
    ):
        print("\n[TEST] Simulating certification service timeout.")
        print("Product ID:", product_id)
        print("Verification request ID:", request_id)
        print("Current retry count:", variables.get("retryCount") or 0)

        return {
            "productId": product_id,
            "verificationRequestId": request_id,
            "certificationValid": None,
        }

    # Normal certification verification.
    payload = {
        "productId": product_id,
        "verificationRequestId": request_id,
        "organicCertificateNumber": certificate,
    }

    publish_message(
        REQUEST_MESSAGE,
        request_id,
        request_id + "-request",
        payload
    )

    print("Certification request published:", request_id)

    return {
        "productId": product_id,
        "verificationRequestId": request_id,
        "certificationValid": None,
    }



def check_certification_record(variables):
    certificate = variables["organicCertificateNumber"].strip().upper()
    status = CERTIFICATION_REGISTRY.get(certificate, "not found")
    print("Certificate:", certificate, "Status:", status)
    return {"certificationValid": status == "valid",
            "certificationReason": status}


def return_certification_result(variables):
    request_id = variables["verificationRequestId"]
    valid = variables["certificationValid"]
    if not isinstance(valid, bool):
        raise ValueError("Certification result must be boolean.")
    publish_message(RESULT_MESSAGE, request_id, request_id + "-result", {
        "certificationValid": valid,
        "certificationReason": variables["certificationReason"],
    })
    print("Certification result published:", request_id, valid)
    return {"certificationResultSent": True}

# ==========================================
# TASK 12: SAVE LISTING AS PENDING
# ==========================================

def save_listing_pending(variables, process_instance_key):

    result = save_validated_product(
        variables,
        process_instance_key
    )

    product_id = result["productId"]
    product = db.get_product(product_id)

    if product is None or product["status"] != "pending":
        raise RuntimeError("Failed to save pending listing.")

    print("\nListing saved as pending verification.")
    print("Product ID:", product_id)
    print("Product name:", product["name"])
    print("Product status:", product["status"])
    print("Database path:", db.DB_PATH)

    return {
        "productId": product_id,
        "productSaved": True,
        "productPublished": False,
        "productStatus": "pending",
        "pendingVerification": True
    }

def remove_organic_claim(variables):
    print("\nRemoving organic claim.")
    print("Product name:", variables.get("productName"))
    print("Previous certificate:",
          variables.get("organicCertificateNumber"))
    print("Organic claim removed successfully.")
    print("Product will be published as non-organic.")

    return {
        "organicClaimed": False,
        "organicCertificateNumber": None,
        "certificationValid": None,
        "certificationReason": None,
        "certificationBody": None,
        "certificateExpiryDate": None,
        "pendingVerification": False,
        "organicClaimRemoved": True
    }

# ==========================================
# REGISTER JOB HANDLERS
# ==========================================

JOB_HANDLERS = {
    "brfn-group32-check-mandatory-fields":
        check_mandatory_fields,

    "brfn-group32-validate-price-quantity":
        validate_price_quantity,

    "brfn-group32-validate-availability-dates":
        validate_availability_dates,

    "brfn-group32-check-food-information":
        check_food_information,

    "brfn-group32-save-validated-product":
        save_validated_product,

    "brfn-group32-publish-product-listing":
        publish_product_listing,

    "brfn-group32-notify-producer-publication":
        notify_producer_publication,

    "brfn-group32-request-certification-verification":
        request_certification_verification,

    "brfn-group32-check-certification-record":
        check_certification_record,

    "brfn-group32-return-certification-result":
        return_certification_result,

    "brfn-group32-save-listing-pending":
        save_listing_pending,

    "brfn-group32-remove-organic-claim":
        remove_organic_claim
}


# ==========================================
# ACTIVATE JOBS FROM CAMUNDA
# ==========================================

def activate_jobs(job_type):
    url = f"{get_base_url()}/jobs/activation"

    payload = {
        "type": job_type,
        "worker": "brfn-group32-worker-a",
        "timeout": 60000,
        "maxJobsToActivate": 1,
        "requestTimeout": 1000
    }

    response = requests.post(
        url,
        headers=get_headers(),
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    return response.json().get("jobs", [])


# ==========================================
# COMPLETE JOBS IN CAMUNDA
# ==========================================

def complete_job(job_key, variables):
    url = f"{get_base_url()}/jobs/{job_key}/completion"

    response = requests.post(
        url,
        headers=get_headers(),
        json={"variables": variables},
        timeout=30
    )

    response.raise_for_status()

    print(f"Job {job_key} completed successfully.")


# ==========================================
# REPORT FAILED JOBS
# ==========================================

def fail_job(job, error):
    job_key = job["jobKey"]

    url = f"{get_base_url()}/jobs/{job_key}/failure"

    retries = max(0, int(job.get("retries", 1)) - 1)

    response = requests.post(
        url,
        headers=get_headers(),
        json={
            "retries": retries,
            "errorMessage": str(error),
            "retryBackOff": 5000
        },
        timeout=30
    )

    response.raise_for_status()

    print(f"Job {job_key} failed.")
    print("Remaining retries:", retries)
    print("Error:", error)


# ==========================================
# MAIN WORKER LOOP
# ==========================================

def run_worker():
    print("Product Listing Worker A started...")
    print("Shared database:", db.DB_PATH)

    print("\nListening for the following job types:")

    for job_type in JOB_HANDLERS:
        print(f"- {job_type}")

    while True:
        try:
            for job_type, handler in JOB_HANDLERS.items():

                jobs = activate_jobs(job_type)

                for job in jobs:
                    job_key = job["jobKey"]
                    variables = job.get("variables", {})

                    print(f"\nProcessing job: {job_key}")
                    print(f"Job type: {job_type}")

                    try:
                        if job_type in (
                            "brfn-group32-save-validated-product",
                            "brfn-group32-save-listing-pending"
                        ):
                            result = handler(
                                variables,
                                job.get("processInstanceKey")
                            )
                        elif job_type == "brfn-group32-request-certification-verification":
                            result = handler(variables, job)
                        else:
                            result = handler(variables)

                    except (
                        sqlite3.Error,
                        ValueError,
                        TypeError,
                        KeyError,
                        OverflowError,
                        RuntimeError
                    ) as error:

                        fail_job(job, error)
                        continue

                    complete_job(job_key, result)

                    print("Job result:", result)

            time.sleep(2)

        except requests.RequestException as error:
            print(f"Connection error: {error}")
            time.sleep(5)

        except KeyboardInterrupt:
            print("\nProduct Listing Worker A stopped.")
            break


if __name__ == "__main__":
    run_worker()
