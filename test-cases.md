# End-to-end test cases – Sprint 3

Owner: Ogan Bertun Alpaydin
Scope: both operational processes, run end to end in Camunda through the producer forms.

| Functionality | BPMN | Forms |
|---|---|---|
| A – Product Listing and Validation | Product_Listing_Operational | Product Listing Form (`Form_0vf8bor`), Correct Certification Information (`Form_1y26k46`), Choose how to proceed (`choose-how-to-proceed-0ak9hkg`) |
| B – Inventory and Seasonal Availability | inventory-seasonal-availability | stock-update (`stock-update-form`) |

## How each test is run

1. Deploy the BPMN and its forms to the UWE Camunda cluster, with the Python workers running (A: Rena, B: Arda).
2. Start a process instance.
3. Complete each user task in Tasklist using the form and the input below.
4. Check the route, variables and any incidents in Operate.
5. Record the actual result, pass/fail and a screenshot in the results log.

Service tasks are completed by the workers, not by hand. Dates are relative to the day the test is run.

## Functionality A – Product Listing and Validation

Base input (valid product): productName "Organic carrots", price 2.50, quantity 100, category vegetables, availabilityStart today, availabilityEnd today + 30 days, farmOrigin "Avon Farm", allergens "None", organicClaimed false.

| ID | Scenario | Change to base input | Expected route | Expected result | Status |
|---|---|---|---|---|---|
| TC-A01 | Successful non-organic publication | – | Enter product details → all checks pass → Organic certification claimed? (no) → Save validated product → Publish product listing → Notify producer of publication | Ends at "Product published" | Not run |
| TC-A02 | Missing mandatory information | Leave a field empty that the worker requires (see R6) | Mandatory fields complete? (no) → Complete missing information → fill in → checks continue | Producer gets the form again; after completing it the product is published | Not run |
| TC-A03 | Invalid price or quantity | price 0 | Form blocks submission (min 0.01). Worker route: Price and quantity valid? (no) → Correct price or quantity (see R6) | Invalid price never reaches the process; after correction the product is published | Not run |
| TC-A04 | Invalid availability dates | availabilityEnd before availabilityStart | Availability dates valid? (no) → Correct availability dates → fix dates → continue | Correction form opens with earlier answers; then published | Not run |
| TC-A05 | Invalid food information | bestBeforeDate before harvestDate (rule to confirm, see R6) | Food information acceptable? (no) → Correct food information → fix → continue | Correction form opens; then published | Not run |
| TC-A06 | Successful organic certification | organicClaimed true, organicCertificateNumber = valid test number | Request certification verification → Receive certification result → Certification valid? (yes) → Save → Publish → Notify | Ends at "Product published" with organic claim kept | Not run |
| TC-A07 | Invalid certification and correction | organicClaimed true, invalid test number; then valid number in Correct Certification Information | Certification valid? (no) → Correct certification information → verified again → published | Correction form opens; second check passes; product published | Not run |
| TC-A08 | Timeout, then publish as non-organic | organicClaimed true, certification service not responding; choose "Publish as non-organic" | Verification timeout ×3 → Retry allowed? (no) → Choose how to proceed → Remove organic claim → Save → Publish | Published without the organic claim | Not run |
| TC-A09 | Timeout, then keep pending | As TC-A08; choose "Keep listing pending" | Choose how to proceed → Save listing as pending | Ends at "Pending verification", not published | Not run |

## Functionality B – Inventory and Seasonal Availability

Base input: productName "Organic carrots", quantity 10, availableFrom today, availableUntil today + 30 days.

| ID | Scenario | Change to base input | Expected route | Expected result | Status |
|---|---|---|---|---|---|
| TC-B01 | Valid stock, in season | – | Update stock and season dates → Check quantity → Check season dates → Save new stock and season → Stock above zero? (yes) → Within season? (yes) → Mark product available | Ends at "Product available", productAvailable = true | Not run |
| TC-B02 | Negative quantity | quantity -1 | Form blocks submission (min 0) | Invalid quantity never reaches the process | Not run |
| TC-B03 | End date before start date | availableUntil before availableFrom | Dates valid? (no) → Correct season dates → fix dates → Check season dates again | Correction form opens with earlier answers; then continues | Not run |
| TC-B04 | Out of stock | quantity 0 | Stock above zero? (no) → Mark product unavailable → Notify producer | Ends at "Product unavailable", productAvailable = false | Not run |
| TC-B05 | Out of season | availableFrom today + 10 days | Within season? (no) → Mark product unavailable → Notify producer | Ends at "Product unavailable" | Not run |

Not covered by these tests: the "Customer order confirmed" start (needs Use Case 2) and the daily season check timer.

## Review findings before running (30 Nov)

Found by checking the current BPMN files and form keys. Each one should be fixed or confirmed before the related tests are run.

| # | Finding | Affects | Owner |
|---|---|---|---|
| R1 | "Receive certification result" correlates on `productId`, but `productId` is only created at "Save validated product", which comes after certification. The message may not be able to correlate. | TC-A06–A09 | Rena |
| R2 | `retryCount` is never set before "Record verification timeout", so `retryCount + 1` gives null and "Retry allowed?" has no true condition. It needs to start at 0. | TC-A08, A09 | Rena |
| R3 | The certificate number used `organicCertificateNumber` in the listing form but `certificationNumber` in Correct Certification Information. | TC-A07 | Bertun – fixed 30 Nov (both forms now use `organicCertificateNumber`) |
| R4 | Variable and job type names must match the BPMN: the gateway reads `foodInformationAcceptable`, and `notify-producer` is already used by B, so A keeps `notify-producer-publication`. | TC-A01–A09, B04, B05 | Rena |
| R5 | A uses `availabilityStart` / `availabilityEnd`, B uses `availableFrom` / `availableUntil` for the same dates. If B reads products created in A, the keys need to be mapped or unified. | A–B integration | Rena, Arda, Ei |
| R6 | The forms already block empty required fields, price below 0.01 and quantity below 0. The worker routes in TC-A02, A03 and A05 are only reachable if the worker checks something the form does not, so these rules need to be agreed. | TC-A02, A03, A05 | Rena, Bertun |
| R7 | The verification timeout is PT10S, which suits testing but is too short for real use. | TC-A08, A09 | Rena |

## Results log

| ID | Date run | Actual result | Pass/Fail | Evidence |
|---|---|---|---|---|
| TC-A01 | | | | |
| TC-A02 | | | | |
| TC-A03 | | | | |
| TC-A04 | | | | |
| TC-A05 | | | | |
| TC-A06 | | | | |
| TC-A07 | | | | |
| TC-A08 | | | | |
| TC-A09 | | | | |
| TC-B01 | | | | |
| TC-B02 | | | | |
| TC-B03 | | | | |
| TC-B04 | | | | |
| TC-B05 | | | | |

Summary: 14 test cases, 0 run.

## AI use

These test cases were drafted with help from Claude (Anthropic). I check them against the BPMN files and forms, and I run every test and record the results myself.
