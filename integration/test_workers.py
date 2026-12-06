import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date, timedelta

from integration_config import WORKER_A_DIR, WORKER_B_DIR

sys.path.insert(0, str(WORKER_A_DIR))
sys.path.insert(0, str(WORKER_B_DIR))

from product_listing_worker import (
    save_validated_product,
    publish_product_listing
)

from worker_b import (
    save_stock,
    reduce_stock,
    load_product
)

from integration_service import validate_product, db


with TemporaryDirectory(ignore_cleanup_errors=True) as temp_dir:

    db.DB_PATH = Path(temp_dir) / "test_products.db"

    start = date.today().isoformat()
    end = (date.today() + timedelta(days=30)).isoformat()

    # Step 1: Worker A saves a product
    variables = {
        "productName": "Fresh Apples",
        "category": "Fruit",
        "price": 2.50,
        "quantity": 50,
        "unit": "kg",
        "farmOrigin": "Bristol",
        "allergens": "None",
        "organicClaimed": False,
        "availabilityStart": start,
        "availabilityEnd": end
    }

    result = save_validated_product(variables, 10001)

    product_id = result["productId"]

    print("PASS: Worker A saved product.")

    # Step 2: Worker A publishes the product
    publish_product_listing({"productId": product_id})

    validate_product(product_id)

    print("PASS: Worker A published product.")

    # Step 3: Worker B updates stock
    save_stock(
        productId=product_id,
        quantity=80,
        availableFrom=start,
        availableUntil=end
    )

    product = db.get_product(product_id)

    assert product["quantity"] == 80

    print("PASS: Worker B updated stock to 80.")

    # Step 4: Worker B processes an order
    reduce_stock(
        productId=product_id,
        orderQuantity=20
    )

    # Step 5: Worker B retrieves updated stock
    result = load_product(productId=product_id)

    assert result["quantity"] == 60

    print("PASS: Worker B retrieved remaining stock of 60.")

    print("\nWorker A and Worker B integration passed.")