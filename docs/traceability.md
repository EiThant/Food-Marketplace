# Traceability: i* → BPMN → Camunda implementation

Group 32 · Bristol Regional Food Network · Sprint 3

Owner: Cem Basogul

This document continues Ei's Sprint 2 review, [Sprint 2 Model Traceability](../Sprint2_Model_Traceability_Ei.docx). That review traced requirements R1–R9 from the i* models to the strategic and operational BPMN. This document keeps the same requirement IDs and adds the last link in the chain: **how each requirement is implemented and tested in Camunda**. It also adds four requirements (R10–R13) from the i* models that the Sprint 2 review did not cover.

**Sources (repo files):**
- i*: `models/istar/BRFN_iStar_SR_model.json`, `models/istar/BRFN_iStar_SD_model.json` (Cem)
- Strategic BPMN: `New BPMN diagram (3).bpmn` (Ei)
- Functionality A: `Product Listing Operational BPMN/Product_Listing_Operatiojna.bpmn` (Rena)
- Functionality B: `inventory-seasonal-availability-final.bpmn` (Arda)
- Worker A: `worker-a/product_listing_worker.py` (Rena)
- Worker B: `workers/functionality_b/worker_b.py`, with the shared database `workers/functionality_b/inventory_db.py` (Arda)
- Integration service and tests: `integration/` (Ei)
- Test cases and results: `test-cases.md`, with evidence in `evidence/sprint3-tests/` (Bertun)

> **Status:** element names, IDs, job types and workers are taken from the repo as of 9 Dec 2026. Test IDs refer to Bertun's [`test-cases.md`](../test-cases.md) (14 test cases and the A → B integration run TC-INT01, all marked as passed).

---

## 1. Chain overview

| Req | i* (SR / SD) | Strategic BPMN | Operational BPMN | Camunda implementation | Worker | Test |
|---|---|---|---|---|---|---|
| R1 Submit product information | SR: Submit product details, Farm and harvest records · SD: Product information | Submit product information | A: Enter product details | User task (candidate group `producers`), form `Form_0vf8bor` | – | TC-A01 |
| R2 Validate product information | SR: Validate product information → helps Trustworthy listings · SD: Validation feedback | Validate product information | A: Check mandatory fields, Validate price and quantity, Validate availability dates, Check food information | Jobs `brfn-group32-check-mandatory-fields`, `brfn-group32-validate-price-quantity`, `brfn-group32-validate-availability-dates`, `brfn-group32-check-food-information` | Worker A | TC-A02–A05 |
| R3 Verify organic certification | SR: Organic claim handled → Verify via certification service · SD: Verify organic certification, Certification claim details, Verification result | Request / verify organic certification | A: Organic certification claimed? → Request certification verification → Receive certification result → Certification valid? | Condition `=organicClaimed = true`; job `brfn-group32-request-certification-verification`; External Certification Service process: jobs `brfn-group32-check-certification-record`, `brfn-group32-return-certification-result`; message `BRFNGroup32CertificationResultReceived` (key `verificationRequestId`) | Worker A | TC-A06, TC-A07 |
| R4 Correct invalid information | SD: Validation feedback | Correct product details | A: Complete missing information, Correct price or quantity, Correct availability dates, Correct food information, Correct certification information | User tasks (candidate group `producers`), forms `Form_0vf8bor`, `Form_1y26k46` | – | TC-A02–A05, TC-A07 |
| R5 Publish validated listing | SD: Product published | Publish product on marketplace | A: Save validated product → Publish product listing → Notify producer of publication | Jobs `brfn-group32-save-validated-product`, `brfn-group32-publish-product-listing`, `brfn-group32-notify-producer-publication` | Worker A | TC-A01, TC-A06, TC-INT01; `integration/test_workers.py` |
| R6 Update stock and season | SR: Update stock quantity, Set seasonal availability period, Record stock and season updates · SD: Timely stock updates, Seasonal availability period | Update stock and seasonal availability | B: Update stock and season dates → Check quantity → Check season dates → Save new stock and season; correction loops | User task, form `stock-update-form`; scripts `=quantity >= 0`, `=date(availableUntil) > date(availableFrom)`; job `save-stock` | Worker B | TC-B01–B03; `functionality-b-available-test.png`; `integration/test_workers.py` |
| R7 Hide zero-stock product | SR: Hide product when stock reaches zero → makes Accurate availability for customers · SD: Accurate product availability | Set product as unavailable | B: Stock above zero? → Mark product unavailable → Notify producer | Condition `=quantity <= 0`; script `productAvailable = false`; job `notify-producer` (Worker B uses `notify-producer-b`, see section 4) | Worker B | TC-B04; `functionality-b-unavailable-test.png` |
| R8 Enforce seasonal availability | SR: Close listing at season end | Inside the update task (no separate decision) | B: Within season? after each stock change; Daily season check → Find products out of season → Mark product unavailable → Notify producer | Date condition on `availableFrom` / `availableUntil`; timer start `R/P1D`; job `find-out-of-season` | Worker B | TC-B05 (daily timer not covered) |
| R9 Handle certification outage | SR: Hold listing until service is back → helps Listing continuity during outages · SD: Verification service availability | No explicit outage path | A: Verification timeout (boundary timer on Receive certification result) → Record verification timeout → Retry allowed? → Choose how to proceed → Save listing as pending | Timer `PT10S`; script `if retryCount = null then 1 else retryCount + 1`; condition `=retryCount < 3`; form `choose-how-to-proceed-0ak9hkg`; job `brfn-group32-save-listing-pending` | Worker A | TC-A08, TC-A09 |
| **R10** Prevent overselling | SD: Overselling prevented | – | B: Customer order confirmed (message start) → Reduce stock quantity → Load product details → Stock above zero? | Message `customer-order-confirmed`; jobs `load-product`, `reduce-stock` | Worker B | TC-INT01, run on the Worker B integration test process (`integration-tests/worker-b/`), not the final B process; `integration/test_workers.py` tests `reduce_stock` locally |
| **R11** Return restocked product to sale | SR: Restocked product back on sale → Re-activate automatically if in season (helps Fast return to sale) | End "Product listed and available" | B: Stock above zero? (yes) → Within season? (yes) → Mark product available | Condition `=quantity > 0` + in-season check; script `productAvailable = true` | – | TC-B01; `functionality-b-available-test.png` |
| **R12** Accurate allergen information | SD: Accurate allergen information (Customer → Producer) | – | A: Check food information → Food information acceptable? → Correct food information | Job `brfn-group32-check-food-information`; form field `allergens` | Worker A | TC-A05 (route only; no allergen-specific case) |
| **R13** List without organic claim | SR (Producer): List without organic claim (helps Low admin burden) | – | A: Choose how to proceed → Publish as non-organic? → Remove organic claim | Condition `=publishChoice = "nonOrganic"`; job `brfn-group32-remove-organic-claim` | Worker A | TC-A08 |

## 2. Design decisions visible in the chain

- **R11:** the SR model has two alternatives for a restocked product: re-activate automatically, or wait for the producer to confirm. Functionality B implements the automatic one, because it helps *Fast return to sale*. The producer-confirmation alternative is not implemented.
- **R9 and R8:** both come from OR alternatives or tasks in the SR model and appear only at the operational level. The strategic BPMN keeps them inside broader activities, as Ei's review notes.
- **R10:** stock reduction is triggered by a message from the Order Management pool (Use Case 2). This is an integration boundary; Use Case 2 itself is not implemented.
- **R3:** the External Certification Service is an executable process with its own jobs. Worker A checks the certificate against a fictional registry (`ORG-001` and `ORG-002` valid, `ORG-003` expired), so the check runs end to end as a simulation.

## 3. i* elements outside our two functionalities

The i* models describe the whole marketplace (Use Cases 1–3). These elements give enterprise context but are not implemented in Task 1.

| i* element | Status |
|---|---|
| Process multi-vendor orders and its sub-tasks; Payment Service dependencies | Use Case 2. Appears only as the collapsed Order Management pool that sends `customer-order-confirmed` (R10). |
| Manage food-safety incidents and its sub-tasks; Notification Service, Administrator and BRFN dependencies | Use Case 3. Not implemented. |
| Respond to quality incidents, Fulfil producer orders (Producer) | Use Cases 2–3. Not implemented. |

## 4. Open implementation points (as of 9 Dec 2026)

1. **Notify job type in Functionality B.** Worker B listens for `notify-producer-b`, but `inventory-seasonal-availability-final.bpmn` in the repo still uses `notify-producer`. The Worker B README says the process was tested with `notify-producer-b`, so the BPMN file in the repo should be updated to match. `test-cases.md` (R10) also reports that the repo file lacks the `producers` candidate group that was added in Camunda.
2. **Duplicate files.** The two copies of each A form (`forms/` and `Product Listing Operational BPMN/Camunda_Forms/`) are now identical but still kept twice. Older process files also sit next to the current ones: `inventory-seasonal-availability.bpmn` (an earlier version of B) and `New BPMN diagram (1).bpmn` (an earlier Use Case 1 diagram that `New BPMN diagram (3).bpmn` replaced; it has no *Certification Valid?* gateway). Keeping one copy of each avoids deploying the wrong one.
3. **Concurrent orders.** `reduce_stock` in `inventory_db.py` never lets stock go below 0, but it reads the quantity before it opens its write transaction, so two orders at the same moment could both take the last item. The integration README lists concurrent stock updates as further work.
4. **Product ID across A and B.** Worker A creates `productId` as `P-<process instance key>`, and Worker B falls back to `demo-product` when no `productId` is passed in. TC-INT01 (2 Dec 2026) showed in Camunda that B can find a product published by A through the `productId` in the order message and reduce its stock. That run used the Worker B integration test process in `integration-tests/worker-b/`, with its own `brfn-group32-test-` job types, so the same check on the final B process is still open.
5. **Test method.** TC-A01–A05 and TC-B01–B05 were recorded in Camunda Test mode with the service tasks completed by hand, so these runs check routes, forms and data flow rather than the worker logic. TC-A06–A09 and TC-INT01 were run with the workers. The daily season check timer (R8) is not covered.
6. **Default flows.** None of the decision gateways in A or B has a default flow, so if a variable is missing, the instance stops with an incident instead of taking a fallback path. This was seen during testing (`test-cases.md`, R8). Adding default flows is recorded here as a future improvement.

**Resolved since 30 Nov 2026:**
- **Retry counter:** *Record verification timeout* now runs `if retryCount = null then 1 else retryCount + 1`, so the first timeout no longer fails.
- **Certification message:** it now correlates on `verificationRequestId`, which Worker A creates together with `productId` in *Request certification verification*.
- **Variable names:** Worker A maps A's `availabilityStart`, `availabilityEnd` and `organicClaimed` to the shared database columns `availableFrom`, `availableUntil` and `isOrganic`.
- **Job workers:** Worker A and Worker B are in the repo.
- **Test results:** all 14 test cases and TC-INT01 are recorded as passed in `test-cases.md`, with screenshots in `evidence/sprint3-tests/` (9 Dec 2026).
- **Old A process file:** the Sprint 2 version of A (`Product_Listing_Operatiojnal.bpmn`) was removed on 7 Dec 2026 (commit `87a79db`).
- **Credentials:** `.env` and `products.db` are git-ignored, and only `.env.example` with placeholder credentials is committed.

---

AI use: Claude helped me draft the first version of this table. I then checked it against our repo files and the i* models.
