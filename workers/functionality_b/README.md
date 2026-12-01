# Functionality B – Python job workers

Job workers for the Camunda 8 process **inventory-seasonal-availability**
(Use Case 1, Functionality B – Inventory & Seasonal Availability).
They complete the process's service tasks automatically, so nobody has to click **Complete job**.

## Job types

| Job type | Service task in the BPMN | What the worker does |
|---|---|---|
| `save-stock` | Save new stock and season | Saves `quantity`, `availableFrom`, `availableUntil` for the product |
| `reduce-stock` | Reduce stock quantity | Reduces stock by `orderQuantity` after a confirmed order (never below 0) |
| `load-product` | Load product details | Returns the product's `quantity` and season dates for the gateways |
| `find-out-of-season` | Find products out of season | Finds products whose season has ended and marks them unavailable |
| `notify-producer-b` | Notify producer | Simulated notification: logs it and saves it in the `notifications` table |

Product data is stored in a simulated shared database (`products.db`, SQLite) through `inventory_db.py`.
Date columns use the group's agreed names: `availableFrom` / `availableUntil`.
If no `productId` is passed into the process, the workers use `demo-product`.

## Setup (once)

1. Create a virtual environment and install the packages (Windows):
   ```
   python -m venv venv
   venv\Scripts\python -m pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and paste your client ID and secret
   (Camunda Hub → UWE Frenchay 2026 → API → your client).
   **Never commit `.env`** – it is listed in `.gitignore`.
3. Create the database with a demo product:
   ```
   venv\Scripts\python inventory_db.py
   ```

## Run

```
venv\Scripts\python worker_b.py
```

Leave the terminal open. Then start the process in Camunda (Test mode or Tasklist).
The service tasks now complete on their own, and each job is logged in the terminal.
Stop the worker with **Ctrl+C**.

## Tested

Both main paths were run in Camunda Test mode on the UWE Frenchay 2026 environment, with no manual *Complete job*:

- Quantity 20, in season → `save-stock` runs → **Product available**
- Quantity 0 → `save-stock` and `notify-producer-b` run → **Product unavailable**

## Notes

- The notify job type is `notify-producer-b` (not `notify-producer`), so it does not clash with the Functionality A worker.
- The notification service is simulated (log + database table), as allowed by the use case.
- `products.db` is a local file, so Functionality A and B workers share it when they run on the same computer (for example, during the demo).
