# Sprint 3 – Service, Interface and Process Integration

## 1. Purpose

The purpose of this integration is to connect Functionality A (Product Listing) and Functionality B (Inventory and Seasonal Availability Management) for the Bristol Regional Food Network marketplace.

## 2. Integration Architecture

Worker A creates and publishes products. Worker B manages stock quantities and seasonal availability.

Both workers use a shared SQLite database and communicate through a unique product ID.

The integration service validates product information and publication status before allowing inventory operations.

## 3. Implementation

- `integration_config.py`: Defines project paths and process identifiers.
- `integration_service.py`: Provides product validation, stock updates and order processing.
- `test_integration.py`: Tests integration services and exception handling.
- `test_workers.py`: Tests interaction between the actual Worker A and Worker B functions.

## 4. Integration Test Results

| Test | Result |
|---|---|
| Empty product ID | Passed |
| Nonexistent product | Passed |
| Unpublished product | Passed |
| Published product | Passed |
| Stock update | Passed |
| Order processing | Passed |
| Insufficient stock | Passed |

All seven local integration service tests passed.

## 5. Worker Integration Results

Worker A successfully created and published a product called Fresh Apples.

The same product ID was passed to Worker B.

- Product ID: P-10001
- Publication status: Published
- Updated stock: 80
- Customer order quantity: 20
- Remaining stock: 60

Both worker functions successfully accessed and updated the shared product data.

## 6. Exception Handling

The integration service prevents operations involving missing product IDs, nonexistent products, unpublished products and insufficient stock. It also includes quantity and availability date validation.

## 7. Limitations and Future Improvements

The integration tests were performed locally using a temporary SQLite database and sample process data.

Live Camunda process integration requires separate verification.

The temporary database cleanup workaround may leave test files on Windows. Concurrent stock updates, duplicate order handling and consistent availability date rules require further review.

## 8. Task 2 Readiness

The integration service provides a reusable foundation for connecting product listing and inventory management to future marketplace interfaces and services.