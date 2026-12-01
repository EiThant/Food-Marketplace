# Traceability: i* → BPMN → Camunda implementation

Group 32 · Bristol Regional Food Network · Sprint 3

Owner: Cem Basogul

This document continues Ei's Sprint 2 review, [Sprint 2 Model Traceability](../Sprint2_Model_Traceability_Ei.docx). That review traced requirements R1–R9 from the i* models to the strategic and operational BPMN. This document keeps the same requirement IDs and adds the last link in the chain: **how each requirement is implemented and tested in Camunda**. It also adds four requirements (R10–R13) from the i* models that the Sprint 2 review did not cover.

**Sources (repo files):**
- i*: `models/istar/BRFN_iStar_SR_model.json`, `models/istar/BRFN_iStar_SD_model.json` (Cem)
- Strategic BPMN: `New BPMN diagram (3).bpmn` (Ei)
- Functionality A: `Product Listing Operational BPMN/Product_Listing_Operatiojna.bpmn` (Rena)
- Functionality B: `inventory-seasonal-availability-final.bpmn` (Arda)
- Variables and deployment: Ei's Sprint 3 documentation

> **Draft status:** element names, IDs and job types are taken from the repo as of 30 Nov 2026. Test IDs refer to Bertun's [`test-cases.md`](../test-cases.md) (14 cases, none run yet as of 1 Dec 2026). The "Worker" column will be completed when Rena's and Arda's job workers are in the repo.

---

## 1. Chain overview

| Req | i* (SR / SD) | Strategic BPMN | Operational BPMN | Camunda implementation | Worker | Test |
|---|---|---|---|---|---|---|
| R1 Submit product information | SR: Submit product details, Farm and harvest records · SD: Product information | Submit product information | A: Enter product details | User task, form `Form_0vf8bor` | – | TC-A01 |
| R2 Validate product information | SR: Validate product information → helps Trustworthy listings · SD: Validation feedback | Validate product information | A: Check mandatory fields, Validate price and quantity, Validate availability dates, Check food information | Jobs `check-mandatory-fields`, `validate-price-quantity`, `validate-availability-dates`, `check-food-information` | Rena | TC-A02–A05 |
| R3 Verify organic certification | SR: Organic claim handled → Verify via certification service · SD: Verify organic certification, Certification claim details, Verification result | Request / verify organic certification | A: Organic certification claimed? → Request certification verification → Receive certification result → Certification valid? | Condition `=organicClaimed = true`; job `request-certification-verification`; message `CertificationResultReceived` (key `productId`) | Rena | TC-A06, TC-A07 |
| R4 Correct invalid information | SD: Validation feedback | Correct product details | A: Complete missing information, Correct price or quantity, Correct availability dates, Correct food information, Correct certification information | User tasks, forms `Form_0vf8bor`, `Form_1y26k46` | – | TC-A02–A05, TC-A07 |
| R5 Publish validated listing | SD: Product published | Publish product on marketplace | A: Save validated product → Publish product listing → Notify producer of publication | Jobs `save-validated-product`, `publish-product-listing`, `notify-producer-publication` | Rena | TC-A01, TC-A06 |
| R6 Update stock and season | SR: Update stock quantity, Set seasonal availability period, Record stock and season updates · SD: Timely stock updates, Seasonal availability period | Update stock and seasonal availability | B: Update stock and season dates → Check quantity → Check season dates → Save new stock and season; correction loops | User task, form `stock-update-form`; scripts `=quantity >= 0`, `=date(availableUntil) > date(availableFrom)`; job `save-stock` | Arda | TC-B01–B03; `functionality-b-available-test.png` |
| R7 Hide zero-stock product | SR: Hide product when stock reaches zero → makes Accurate availability for customers · SD: Accurate product availability | Set product as unavailable | B: Stock above zero? → Mark product unavailable → Notify producer | Condition `=quantity <= 0`; script `productAvailable = false`; job `notify-producer` | Arda | TC-B04; `functionality-b-unavailable-test.png` |
| R8 Enforce seasonal availability | SR: Close listing at season end | Inside the update task (no separate decision) | B: Within season? after each stock change; Daily season check → Find products out of season → Mark product unavailable → Notify producer | Date condition on `availableFrom` / `availableUntil`; timer start `R/P1D`; job `find-out-of-season` | Arda | TC-B05 (daily timer not covered) |
| R9 Handle certification outage | SR: Hold listing until service is back → helps Listing continuity during outages · SD: Verification service availability | No explicit outage path | A: Verification timeout (boundary timer on Receive certification result) → Record verification timeout → Retry allowed? → Choose how to proceed → Save listing as pending | Timer `PT10S`; script `retryCount + 1`; condition `=retryCount < 3`; form `choose-how-to-proceed-0ak9hkg`; job `save-listing-pending` | Rena | TC-A08, TC-A09 |
| **R10** Prevent overselling | SD: Overselling prevented | – | B: Customer order confirmed (message start) → Reduce stock quantity → Load product details → Stock above zero? | Message `customer-order-confirmed`; jobs `load-product`, `reduce-stock` | Arda | Not covered (needs Use Case 2) |
| **R11** Return restocked product to sale | SR: Restocked product back on sale → Re-activate automatically if in season (helps Fast return to sale) | End "Product listed and available" | B: Stock above zero? (yes) → Within season? (yes) → Mark product available | Condition `=quantity > 0` + in-season check; script `productAvailable = true` | – | TC-B01; `functionality-b-available-test.png` |
| **R12** Accurate allergen information | SD: Accurate allergen information (Customer → Producer) | – | A: Check food information → Food information acceptable? → Correct food information | Job `check-food-information`; form field `allergens` | Rena | TC-A05 (route only; no allergen-specific case) |
| **R13** List without organic claim | SR (Producer): List without organic claim (helps Low admin burden) | – | A: Choose how to proceed → Publish as non-organic? → Remove organic claim | Condition `=publishChoice = "nonOrganic"`; job `remove-organic-claim` | Rena | TC-A08 |

## 2. Design decisions visible in the chain

- **R11:** the SR model has two alternatives for a restocked product: re-activate automatically, or wait for the producer to confirm. Functionality B implements the automatic one, because it helps *Fast return to sale*. The producer-confirmation alternative is not implemented.
- **R9 and R8:** both come from OR alternatives or tasks in the SR model and appear only at the operational level. The strategic BPMN keeps them inside broader activities, as Ei's review notes.
- **R10:** stock reduction is triggered by a message from the Order Management pool (Use Case 2). This is an integration boundary; Use Case 2 itself is not implemented.

## 3. i* elements outside our two functionalities

The i* models describe the whole marketplace (Use Cases 1–3). These elements give enterprise context but are not implemented in Task 1.

| i* element | Status |
|---|---|
| Process multi-vendor orders and its sub-tasks; Payment Service dependencies | Use Case 2. Appears only as the collapsed Order Management pool that sends `customer-order-confirmed` (R10). |
| Manage food-safety incidents and its sub-tasks; Notification Service, Administrator and BRFN dependencies | Use Case 3. Not implemented. |
| Respond to quality incidents, Fulfil producer orders (Producer) | Use Cases 2–3. Not implemented. |

## 4. Open implementation points

1. **Variable names differ between A and B.** A uses `availabilityStart`, `availabilityEnd`, `organicClaimed`; B and the shared forms README use `availableFrom`, `availableUntil`, `isOrganic`. To be settled in Ei's variable documentation.
2. **Correlation key `productId`** for "Receive certification result" (R3) is not set by any form in A. It must be set before that task, or the result message will not correlate (also review finding 1 in `test-cases.md`).
3. **Retry counter `retryCount`** (R9) is not set before the first timeout in A. *Record verification timeout* runs `retryCount + 1` with no starting value, so the first timeout would end in an incident. It must be set to 0 before the first certification request (also review finding 2 in `test-cases.md`).
4. **Job workers:** none are in the repo yet. Every job type above needs a worker (Rena for A, Arda for B) before end-to-end tests can pass.
5. **Duplicate form files.** `forms/` and `Product Listing Operational BPMN/Camunda_Forms/` both contain `Form_1y26k46` and `choose-how-to-proceed-0ak9hkg` with the same IDs. Since 30 Nov only the `forms/` copies have the explanation text, and only the `forms/` copy of `Form_1y26k46` uses the `organicCertificateNumber` key, so the older copies should be removed or updated before deployment.

---

AI use: Claude helped me draft the first version of this table. I then checked it against our repo files and the i* models.
