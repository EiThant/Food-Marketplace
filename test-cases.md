# End-to-end test cases – Sprint 3

Owner: Ogan Bertun Alpaydin
Scope: both operational processes, run end to end in Camunda through the producer forms.

| Functionality | BPMN | Forms |
|---|---|---|
| A – Product Listing and Validation | Product_Listing_Operatiojna | Product Listing Form (`Form_0vf8bor`), Correct Certification Information (`Form_1y26k46`), Choose how to proceed (`choose-how-to-proceed-0ak9hkg`) |
| B – Inventory and Seasonal Availability | inventory-seasonal-availability (`inventory-seasonal-availability-final.bpmn`) | stock-update (`stock-update-form`) |

## How each test is run

The tests were run in two ways.

1. **Camunda Test mode** (Web Modeler, UWE Frenchay 2026), by Bertun on 6 and 8 Dec. My account cannot start instances on the cluster, so I ran the tests in the Test tab. User tasks were completed through the forms. Service tasks were completed by hand ("Complete job"), and the variables the workers would normally return (for example `mandatoryFieldsComplete` or `verificationRequestId`) were added by hand. This checks the routes, forms and data flow, not the worker logic. Every run that reached an end event was saved as a Camunda test case.
2. **With the Python workers**, by Aye on 1, 2 and 8 Dec, checked in Operate. This was used for TC-A06, TC-A07 and the A → B integration run, because the 10-second verification timeout is too short to send the certification result by hand (see R7).

Dates are relative to the day the test is run.

## Functionality A – Product Listing and Validation

Base input (valid product): productName "Organic carrots", price 2.50, quantity 100, category vegetables, availabilityStart today, availabilityEnd today + 30 days, farmOrigin "Avon Farm", allergens "None", organicClaimed false.

| ID | Scenario | Change to base input | Expected route | Expected result | Status |
|---|---|---|---|---|---|
| TC-A01 | Successful non-organic publication | – | Enter product details → all checks pass → Organic certification claimed? (no) → Save validated product → Publish product listing → Notify producer of publication | Ends at "Product published" | Pass |
| TC-A02 | Missing mandatory information | Product name left empty (see R6) | Mandatory fields complete? (no) → Complete missing information → fill in → checks continue | Producer gets the form again; after completing it the product is published | Pass |
| TC-A03 | Invalid price or quantity | price 0 | Form blocks submission (min 0.01). Worker route: Price and quantity valid? (no) → Correct price or quantity (see R6) | Invalid price never reaches the process; after correction the product is published | Pass |
| TC-A04 | Invalid availability dates | availabilityEnd before availabilityStart | Availability dates valid? (no) → Correct availability dates → fix dates → continue | Correction form opens with earlier answers; then published | Pass |
| TC-A05 | Invalid food information | bestBeforeDate before harvestDate (rule to confirm, see R6) | Food information acceptable? (no) → Correct food information → fix → continue | Correction form opens; then published | Pass |
| TC-A06 | Successful organic certification | organicClaimed true, organicCertificateNumber = valid test number | Request certification verification → Receive certification result → Certification valid? (yes) → Save → Publish → Notify | Ends at "Product published" with organic claim kept | Pass (workers) |
| TC-A07 | Invalid certification and correction | organicClaimed true, invalid test number; then valid number in Correct Certification Information | Certification valid? (no) → Correct certification information → verified again → published | Correction form opens; second check passes; product published | Pass (workers) |
| TC-A08 | Timeout, then publish as non-organic | organicClaimed true, certification service not responding; choose "Publish as non-organic" | Verification timeout ×3 → Retry allowed? (no) → Choose how to proceed → Remove organic claim → Save → Publish | Published without the organic claim | Pass |
| TC-A09 | Timeout, then keep pending | As TC-A08; choose "Keep listing pending" | Choose how to proceed → Save listing as pending | Ends at "Pending verification", not published | Pass |

## Functionality B – Inventory and Seasonal Availability

Base input: productName "Organic carrots", quantity 10, availableFrom today, availableUntil today + 30 days.

| ID | Scenario | Change to base input | Expected route | Expected result | Status |
|---|---|---|---|---|---|
| TC-B01 | Valid stock, in season | – | Update stock and season dates → Check quantity → Check season dates → Save new stock and season → Stock above zero? (yes) → Within season? (yes) → Mark product available | Ends at "Product available", productAvailable = true | Pass |
| TC-B02 | Negative quantity | quantity -1 | Form blocks submission (min 0) | Invalid quantity never reaches the process | Pass |
| TC-B03 | End date before start date | availableUntil before availableFrom | Dates valid? (no) → Correct season dates → fix dates → Check season dates again | Correction form opens with earlier answers; then continues | Pass |
| TC-B04 | Out of stock | quantity 0 | Stock above zero? (no) → Mark product unavailable → Notify producer | Ends at "Product unavailable", productAvailable = false | Pass |
| TC-B05 | Out of season | availableFrom today + 10 days | Within season? (no) → Mark product unavailable → Notify producer | Ends at "Product unavailable" | Pass |

## Integration – A → B

| ID | Scenario | Input | Expected route | Expected result | Status |
|---|---|---|---|---|---|
| TC-INT01 | Product published in A is ordered in B | A: a valid non-organic product. B: "Customer order confirmed" message with the same `productId` and an order quantity | A ends at "Product published"; B: Reduce stock quantity → Load product details → Stock above zero? → Within season? → Mark product available | B finds the product by `productId` and reduces its stock | Pass (workers) |

Not covered: the daily season check timer (it cannot be advanced in Test mode).

## Findings

R1–R7 were found by checking the BPMN files and form keys on 30 Nov. R8–R10 were found while running the tests on 6–8 Dec.

| # | Finding | Affects | Status |
|---|---|---|---|
| R1 | "Receive certification result" correlates on `productId`, but `productId` is only created at "Save validated product", which comes after certification. The message may not be able to correlate. | TC-A06–A09 | Resolved: the current BPMN correlates on `verificationRequestId`, which the Request certification verification worker returns together with `productId` |
| R2 | `retryCount` is never set before "Record verification timeout", so `retryCount + 1` gives null and "Retry allowed?" has no true condition. It needs to start at 0. | TC-A08, A09 | Resolved: the script is now `if retryCount = null then 1 else retryCount + 1`. Confirmed in TC-A08 (retryCount reached 3) |
| R3 | The certificate number used `organicCertificateNumber` in the listing form but `certificationNumber` in Correct Certification Information. | TC-A07 | Bertun – fixed 30 Nov (both forms now use `organicCertificateNumber`) |
| R4 | Variable and job type names must match the BPMN: the gateway reads `foodInformationAcceptable`, and `notify-producer` is already used by B, so A keeps `notify-producer-publication`. | TC-A01–A09, B04, B05 | A matches. Open for B: Worker B now listens on `notify-producer-b`, but the B BPMN still uses `notify-producer`, so Notify producer will not be picked up by the worker (Arda) |
| R5 | A uses `availabilityStart` / `availabilityEnd`, B uses `availableFrom` / `availableUntil` for the same dates. If B reads products created in A, the keys need to be mapped or unified. | TC-INT01 | Open (Aye, Arda) |
| R6 | The forms already block empty required fields, price below 0.01 and quantity below 0. The worker routes in TC-A02, A03 and A05 are only reachable if the worker checks something the form does not, so these rules need to be agreed. | TC-A02, A03, A05 | Confirmed: the forms block these inputs (TC-A02, A03). The worker routes were tested in Test mode by setting the gateway variable to false (TC-A04, A05) |
| R7 | The verification timeout is PT10S, which suits testing but is too short for real use. | TC-A06–A09 | Open. It also means TC-A06 and A07 cannot be completed by hand in Test mode: the timer always fires before the result can be sent, so they were run with the workers |
| R8 | No gateway has a default flow. If a variable is missing, the instance stops with the incident "Expected at least one condition to evaluate to true, or to have a default flow". Seen in Test mode when a job was completed before the variables were added. With the workers the variables are always set, so this is an improvement, not a bug ([screenshot](evidence/sprint3-tests/R8-gateway-incident.png)). | All | Open, also listed in the traceability document |
| R9 | The process name of A is still "New BPMN diagram", so that is what Operate and Tasklist show. | A | Open (Aye) |
| R10 | The B BPMN in the repository does not have the `producers` candidate group that was added in Camunda, so the repository file is older than the deployed one. | B | Open (Arda) |

## Results log

| ID | Date run | Actual result | Pass/Fail | Evidence |
|---|---|---|---|---|
| TC-A01 | 6 Dec | Ended at Product published. organicClaimed false skipped certification. Instance 4503599684546497 | Pass | [TC-A01-path.png](evidence/sprint3-tests/TC-A01-path.png), [TC-A01-variables.png](evidence/sprint3-tests/TC-A01-variables.png), [TC-A01-saved-test-case.png](evidence/sprint3-tests/TC-A01-saved-test-case.png) |
| TC-A02 | 6 Dec | Empty Product name: "Field is required.", Complete disabled | Pass | [TC-A02-form-blocked.png](evidence/sprint3-tests/TC-A02-form-blocked.png) |
| TC-A03 | 6 Dec | Price 0: "Field must have minimum value of 0.01.", Complete disabled | Pass | [TC-A03-form-blocked.png](evidence/sprint3-tests/TC-A03-form-blocked.png) |
| TC-A04 | 6 Dec | availabilityDatesValid set to false → Correct availability dates opened with the earlier answers → dates fixed → Product published. Instance 6755399498233918 | Pass | [TC-A04-correction-task.png](evidence/sprint3-tests/TC-A04-correction-task.png), [TC-A04-correction-form-prefilled.png](evidence/sprint3-tests/TC-A04-correction-form-prefilled.png), [TC-A04-path.png](evidence/sprint3-tests/TC-A04-path.png) |
| TC-A05 | 6 Dec | foodInformationAcceptable set to false → Correct food information → corrected → Product published. Instance 2251799871986149 | Pass | [TC-A05-correction-task.png](evidence/sprint3-tests/TC-A05-correction-task.png), [TC-A05-path.png](evidence/sprint3-tests/TC-A05-path.png) |
| TC-A06 | 8 Dec | Test mode: not possible by hand, the timer fired before the result could be sent (instances 2251799872459713, 6755399498664624, see R7). With the workers (Aye): ORG-001 → check certification record: valid → result message correlated → Certification valid? yes → Save → Publish → Notify → Product published as an organic product ("Organic Apples A06"). Instance 6755399498861100 | Pass (workers) | [TC-A06-attempt-timeout.png](evidence/sprint3-tests/TC-A06-attempt-timeout.png), [TC-A06-workers-operate.jpg](evidence/sprint3-tests/TC-A06-workers-operate.jpg), [TC-A06-workers-log.jpg](evidence/sprint3-tests/TC-A06-workers-log.jpg) |
| TC-A07 | 1–2 Dec (workers) | With the workers (Aye): ORG-999 (not found, invalid) → Correct certification information → ORG-001 (valid) → Product published. Instance 4503599683588929 (2 Dec) | Pass (workers) | [TC-A07-workers-operate.jpg](evidence/sprint3-tests/TC-A07-workers-operate.jpg) |
| TC-A08 | 6 Dec | ORG-12345, no result sent. First stopped with an incident because `verificationRequestId` was missing (the worker normally returns it); added by hand and retried. Then 3 timeouts (retryCount = 3) → Choose how to proceed → Publish as non-organic → Remove organic claim → Product published. Instance 2251799872012567. Also run with the workers by Aye (instance 6755399497143989, 1 Dec) | Pass | [TC-A08-verificationRequestId-incident.png](evidence/sprint3-tests/TC-A08-verificationRequestId-incident.png), [TC-A08-timeout-retry-loop.png](evidence/sprint3-tests/TC-A08-timeout-retry-loop.png), [TC-A08-retryCount-3.png](evidence/sprint3-tests/TC-A08-retryCount-3.png), [TC-A08-choose-how-to-proceed-reached.png](evidence/sprint3-tests/TC-A08-choose-how-to-proceed-reached.png), [TC-A08-choose-how-to-proceed-form.png](evidence/sprint3-tests/TC-A08-choose-how-to-proceed-form.png), [TC-A08-path.png](evidence/sprint3-tests/TC-A08-path.png), [TC-A08-workers-operate.jpg](evidence/sprint3-tests/TC-A08-workers-operate.jpg) |
| TC-A09 | 6 Dec | 3 timeouts → Choose how to proceed → Keep listing pending → Save listing as pending → Pending verification, not published. Instance 2251799872033020. Also run with the workers by Aye (instance 6755399497264813, 2 Dec) | Pass | [TC-A09-path.png](evidence/sprint3-tests/TC-A09-path.png), [TC-A09-workers-operate.jpg](evidence/sprint3-tests/TC-A09-workers-operate.jpg) |
| TC-B01 | 8 Dec | Quantity 10, in season → Product available. Instance 2251799872642955 | Pass | [TC-B01-path.png](evidence/sprint3-tests/TC-B01-path.png) |
| TC-B02 | 8 Dec | Quantity -1: "Field must have minimum value of 0.", Complete disabled | Pass | [TC-B02-form-blocked.png](evidence/sprint3-tests/TC-B02-form-blocked.png) |
| TC-B03 | 8 Dec | End 01/12/2026 before start 08/12/2026 → Correct season dates opened with the earlier answers → fixed → Product available. Instance 4503599685167053 | Pass | [TC-B03-correction-form-prefilled.png](evidence/sprint3-tests/TC-B03-correction-form-prefilled.png), [TC-B03-path.png](evidence/sprint3-tests/TC-B03-path.png) |
| TC-B04 | 8 Dec | Quantity 0 → Mark product unavailable → Notify producer → Product unavailable. Instance 6755399498854462 | Pass | [TC-B04-path.png](evidence/sprint3-tests/TC-B04-path.png) |
| TC-B05 | 8 Dec | Start 18/12/2026 → Within season? no → Mark product unavailable → Notify producer → Product unavailable. Instance 4503599685174642 | Pass | [TC-B05-path.png](evidence/sprint3-tests/TC-B05-path.png) |
| TC-INT01 | 2 Dec (workers) | Run by Aye. A (instance 4503599683602783) published "Fresh Spinach", productId P-4503599683602783, quantity 100. B ("Worker B Integration Test" process, instance 2251799870644996) started from Customer order confirmed with the same productId, orderQuantity 20, ended at Product available with quantity 60. Before this run, Aye tested Arda's stock reduction function directly in Python with 20 units (100 → 80), so the Camunda order took it from 80 to 60 | Pass (workers) | [TC-INT01-A-operate.jpg](evidence/sprint3-tests/TC-INT01-A-operate.jpg), [TC-INT01-B-operate.jpg](evidence/sprint3-tests/TC-INT01-B-operate.jpg) |

Summary: 14 test cases and 1 integration run, all passed. 12 were run by Bertun in Test mode. TC-A06, TC-A07 and TC-INT01 were run with the workers by Aye and checked by Bertun. TC-A08 and A09 passed both in Test mode and with the workers.

Saved Camunda test cases: TC-A01, A04, A05, A08, A09 (Product_Listing_Operatiojna) and TC-B01, B03, B04, B05 (inventory-seasonal-availability) ([A list](evidence/sprint3-tests/saved-test-cases-6dec.png), [B list](evidence/sprint3-tests/TC-B-saved-test-cases.png)). The form-block tests (A02, A03, B02) stop before the process continues, so they are recorded with screenshots only.

## AI use

These test cases were drafted with help from Claude (Anthropic). I checked them against the BPMN files and forms, ran the Test-mode tests and recorded all the results myself. The worker runs were done by Aye, as noted above.
