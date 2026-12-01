
import time
import requests
from datetime import date
from camunda_connection import get_base_url, get_headers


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
        check_food_information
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
        json={
            "variables": variables
        },
        timeout=30
    )

    response.raise_for_status()

    print(f"Job {job_key} completed successfully.")


# ==========================================
# MAIN WORKER LOOP
# ==========================================

def run_worker():
    print("Product Listing Worker A started...")
    print("Listening for the following job types:")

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

                    result = handler(variables)

                    complete_job(job_key, result)

                    print("Validation result:", result)

            time.sleep(2)

        except requests.RequestException as error:
            print(f"Connection error: {error}")
            time.sleep(5)

        except KeyboardInterrupt:
            print("\nProduct Listing Worker A stopped.")
            break


if __name__ == "__main__":
    run_worker()
