# Camunda Forms – Use Case 1

Owner: Ogan Bertun Alpaydin (forms and producer user tasks)

## Forms and the user tasks that use them

| File | Form ID | Used by | Process |
|---|---|---|---|
| `product-listing-operational.form` | `Form_0vf8bor` | "Enter product details", "Complete missing information", "Correct price or quantity", "Correct availability dates", "Correct food information" | A – Product_Listing_Operatiojna |
| `Correct Certification Information.form` | `Form_1y26k46` | "Correct certification information" | A – Product_Listing_Operatiojna |
| `Choose how to proceed.form` | `choose-how-to-proceed-0ak9hkg` | "Choose how to proceed" | A – Product_Listing_Operatiojna |
| `stock-update.form` | `stock-update-form` | "Update stock and season dates", "Correct quantity", "Correct season dates" | B – inventory-seasonal-availability |
| `product-listing.form` | `product-listing-form` | "Submit Product information", "Correct product details" | First version of A (New BPMN diagram (1)) |

I made `product-listing.form` and `stock-update.form`. The three Functionality A forms (`product-listing-operational.form`, `Correct Certification Information.form` and `Choose how to proceed.form`) were first made by Aye. I linked them to the user tasks, made the certificate number key the same in both forms and added the explanation texts.

All producer user tasks are assigned to the `producers` candidate group. The correction tasks reuse the same form, so the producer sees their earlier answers.

## Form keys (process variables)

The form keys become process variables, so they must match the names used in the BPMN and by the workers.

### Product listing (`Form_0vf8bor`)

| Key | Type | Rule | Read by |
|---|---|---|---|
| `productName` | text | required | workers |
| `description` | text | optional | workers |
| `price` | number | required, min 0.01, 2 decimals | "Validate price and quantity" |
| `quantity` | number | required, min 0, whole number | "Validate price and quantity" |
| `category` | select | required (vegetables, fruits, dairy, meat, bakery, other) | workers |
| `availabilityStart`, `availabilityEnd` | date | required | "Validate availability dates" |
| `farmOrigin` | text | required | "Check food information" |
| `harvestDate`, `bestBeforeDate` | date | optional | "Check food information" |
| `allergens` | text | required ("None" if none) | "Check food information" |
| `organicClaimed` | boolean | – | "Organic certification claimed?" gateway |
| `organicCertificateNumber` | text | required, shown only when `organicClaimed` is ticked | "Request certification verification" |

### Correct certification information (`Form_1y26k46`)

Shows a message explaining that the certificate could not be verified.

| Key | Type | Rule |
|---|---|---|
| `organicCertificateNumber` | text | required (same key as the listing form, so the corrected number replaces the old one) |
| `certificationBody` | text | required |
| `certificateExpiryDate` | date | required |

### Choose how to proceed (`choose-how-to-proceed-0ak9hkg`)

Shows a message explaining that the certificate could not be verified after 3 attempts.

| Key | Type | Rule | Read by |
|---|---|---|---|
| `publishChoice` | radio | required: `nonOrganic` or `pending` | "Publish as non-organic?" gateway |

### Stock update (`stock-update-form`)

| Key | Type | Rule | Read by |
|---|---|---|---|
| `productName` | text | read-only, shown to the producer | workers |
| `quantity` | number | required, min 0 | "Check quantity", "Stock above zero?" |
| `availableFrom`, `availableUntil` | date | required | "Check season dates", "Within season?" |

## Testing

End-to-end test cases for both processes are in [`test-cases.md`](../test-cases.md).

## AI use

Claude (Anthropic) helped draft the first versions of `product-listing.form` and `stock-update.form` and helped me check the forms against the BPMN files. I imported, tested and edited the forms in Camunda, linked them to the user tasks and assigned the producers group myself.
