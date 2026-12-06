from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date, timedelta

from integration_service import (
    validate_product,
    update_stock,
    process_order,
    db
)


with TemporaryDirectory(ignore_cleanup_errors=True) as temp_dir:

    db.DB_PATH = Path(temp_dir) / "test_products.db"

    # Test 1: Empty product ID
    try:
        validate_product("")
    except ValueError as error:
        print("PASS - Test 1:", error)
    else:
        raise AssertionError("Empty product ID accepted.")

    # Test 2: Nonexistent product
    try:
        validate_product("INVALID-PRODUCT")
    except ValueError as error:
        print("PASS - Test 2:", error)
    else:
        raise AssertionError("Unknown product accepted.")

    # Test 3: Pending product
    db.create_product(
        "TEST-001",
        name="Apples",
        status="pending"
    )

    try:
        validate_product("TEST-001")
    except ValueError as error:
        print("PASS - Test 3:", error)
    else:
        raise AssertionError("Pending product accepted.")

    # Test 4: Published product
    db.set_status("TEST-001", "published")

    product = validate_product("TEST-001")

    assert product["status"] == "published"

    print("PASS - Test 4: Published product accepted.")
    print("Product name:", product["name"])

    # Test 5: Update stock
    start = date.today().isoformat()
    end = (date.today() + timedelta(days=30)).isoformat()

    product = update_stock("TEST-001", 80, start, end)

    assert product["quantity"] == 80
    assert product["available"] == 1

    print("PASS - Test 5: Stock updated to 80.")

    # Test 6: Process customer order
    product = process_order("TEST-001", 20)

    assert product["quantity"] == 60

    print("PASS - Test 6: Remaining stock is 60.")

    # Test 7: Insufficient stock
    try:
        process_order("TEST-001", 100)
    except ValueError as error:
        print("PASS - Test 7:", error)
    else:
        raise AssertionError("Excessive order accepted.")

    assert validate_product("TEST-001")["quantity"] == 60

    print("\nAll 7 integration tests passed.")