# Functionality A – Product Listing and Validation

## 1. Overview

This Python job worker was developed for Sprint 3 of the Bristol Regional Food Network (BRFN) Digital Marketplace project by Group 32.

The purpose of this worker is to automate the service tasks in the Product Listing and Validation operational BPMN process. Producers interact with Camunda Forms, while the Python worker automatically handles product validation, organic certification, database operations, publication and notifications.

The worker communicates with Camunda 8 through the REST API using OAuth authentication.

## 2. Technologies Used

- Python 3
- Camunda 8
- REST API
- OAuth 2.0
- SQLite
- FEEL (Friendly Enough Expression Language)
- Python Requests
- Python-dotenv
- Git and GitHub

## 3. Project Structure

```text
Food-Marketplace/
├── worker-a/
│   ├── product_listing_worker.py
│   ├── camunda_connection.py
│   ├── integration_check.py
│   ├── requirements.txt
│   ├── .gitignore
│   └── .env (local configuration)
├── workers/
│   ├── products.db (generated locally)
│   └── functionality_b/
│       ├── inventory_db.py
│       └── worker_b.py
└── integration-tests/
    └── worker-b/
```

| File | Purpose |
|---|---|
| `product_listing_worker.py` | Contains the main Python job handlers and job execution logic. |
| `camunda_connection.py` | Manages Camunda connectivity, OAuth authentication and access token caching. |
| `integration_check.py` | Checks connectivity between Python and Camunda. |
| `requirements.txt` | Lists the required Python dependencies. |
| `inventory_db.py` | Provides shared database operations for Functionality A and B. |
| `.env` | Stores local Camunda configuration and credentials. |

## 4. Installation and Configuration

### Step 1 – Clone the repository

```bash
git clone https://github.com/EiThant/Food-Marketplace.git
cd Food-Marketplace/worker-a
```

### Step 2 – Create a virtual environment

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3 – Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4 – Configure Camunda credentials

Create a `.env` file inside the `worker-a` directory and provide the appropriate Camunda cluster credentials.

The configuration must match the environment variable names used in `camunda_connection.py`.

The `.env` file contains confidential information and must not be committed to GitHub.

### Step 5 – Check connectivity

```bash
python integration_check.py
```

### Step 6 – Start the worker

```bash
python product_listing_worker.py
```

The worker will authenticate with Camunda and continuously listen for its registered job types.

Ensure that the latest operational BPMN diagram and its associated forms are deployed to the correct Camunda cluster before starting a process instance.

To stop the worker, press `Ctrl + C`.

## 5. Implemented Job Handlers

The implementation contains 12 Python job handlers and one FEEL script task.

All Python job types use the `brfn-group32-` prefix to reduce conflicts with other workers on the shared university Camunda cluster.

| Job Type | Responsibility |
|---|---|
| `brfn-group32-check-mandatory-fields` | Checks whether required product information has been provided. |
| `brfn-group32-validate-price-quantity` | Validates product price and quantity. |
| `brfn-group32-validate-availability-dates` | Checks the product availability period. |
| `brfn-group32-check-food-information` | Validates food information and relevant dates. |
| `brfn-group32-save-validated-product` | Saves validated product information to SQLite. |
| `brfn-group32-publish-product-listing` | Updates the product status to published. |
| `brfn-group32-notify-producer-publication` | Records a publication notification. |
| `brfn-group32-request-certification-verification` | Sends a certification verification request. |
| `brfn-group32-check-certification-record` | Checks the simulated certification records. |
| `brfn-group32-return-certification-result` | Returns the certification result to the original process. |
| `brfn-group32-save-listing-pending` | Saves a product without publishing it. |
| `brfn-group32-remove-organic-claim` | Removes organic certification information before non-organic publication. |

### FEEL Script Task

The Record Verification Timeout script task increments the retry counter directly within Camunda.

```feel
if retryCount = null then 1 else retryCount + 1
```

This allows the process to limit certification verification to three attempts, including the initial attempt.

## 6. Process Execution

The normal product listing process follows these steps:

1. The producer enters product information using a Camunda Form.
2. The Python worker checks mandatory fields.
3. Price, quantity, availability dates and food information are validated.
4. Organic certification is verified if the product is claimed to be organic.
5. Validated product information is saved to SQLite.
6. The product listing status is changed to published.
7. A publication notification is recorded.

If validation fails, the producer is directed to the appropriate correction task before the process continues.

### Camunda Process IDs

| Process | Process ID |
|---|---|
| Product Listing and Validation | `Process_1yxemn7` |
| External Certification Service | `Process_1lbfd9e` |

The Product Listing and Validation process can be started through Camunda Tasklist. Process execution and variables can be monitored through Camunda Operate.

## 7. Organic Certification

A simulated external certification service is implemented to demonstrate communication between the product listing process and an external verification process.

### Test Certificates

| Certificate Number | Expected Result |
|---|---|
| `ORG-001` | Valid |
| `ORG-002` | Valid |
| `ORG-003` | Expired |
| `ORG-999` | Not found |

Each verification attempt uses a unique `verificationRequestId` to ensure that the certification result is returned to the correct process instance.

The following Camunda messages are used:

- `BRFNGroup32CertificationVerificationRequested`
- `BRFNGroup32CertificationResultReceived`

### Timeout and Retry Handling

The process waits for a certification result using a 10-second timeout configured for demonstration purposes.

If no response is received, the process retries verification. After three unsuccessful attempts, the producer can choose to:

- Publish the product without the organic label.
- Save the product as pending verification.

### Simulating a Timeout

To test the timeout workflow on macOS or Linux, start the worker using:

```bash
BRFN_TIMEOUT_TEST=1 python product_listing_worker.py
```

Enter `ORG-TIMEOUT` as the organic certificate number.

This deliberately suppresses the verification request to simulate an unavailable certification service.

For normal certification testing, start the worker without enabling timeout mode:

```bash
python product_listing_worker.py
```

## 8. Shared SQLite Database

Although a database was not mandatory for Sprint 3, SQLite was selected to demonstrate data sharing between Functionality A and Functionality B.

SQLite allows both workers to share product information without requiring a separate database server.

The database is stored locally at:

```text
workers/products.db
```

The shared database contains the following 18 product fields:

| Field | Purpose |
|---|---|
| `productId` | Unique product identifier |
| `name` | Product name |
| `description` | Product description |
| `category` | Product category |
| `price` | Product price |
| `unit` | Unit of measurement |
| `farmOrigin` | Product origin |
| `allergens` | Allergen information |
| `harvestDate` | Harvest date |
| `bestBefore` | Best-before date |
| `isOrganic` | Organic product indicator |
| `certificationNumber` | Organic certificate number |
| `certificationValid` | Certification verification result |
| `status` | Publication status |
| `quantity` | Available stock quantity |
| `availableFrom` | Availability start date |
| `availableUntil` | Availability end date |
| `available` | Stock and seasonal availability indicator |

Worker A creates and publishes products, while Worker B retrieves products and manages their stock and seasonal availability.

Both workers use the same product ID and database structure. For the local integration demonstration, both workers access the same database file on the same machine.

The database also contains a notifications table for recording producer notifications.

### Publication Status

| Status | Meaning |
|---|---|
| `pending` | Product has been saved but has not been published. |
| `published` | Product has been successfully published. |
| `rejected` | Product has been rejected. |

Publication status and stock availability are separate fields. A product with available stock should not automatically be treated as published.

## 9. Integration with Functionality B

Integration testing was conducted to verify that both Python workers could access and update the same product information.

The test used a product called Fresh Spinach.

**Product ID:** `P-4503599683602783`

| Test Step | Stock Quantity |
|---|---:|
| Product published by Worker A | 100 |
| Direct Worker B stock reduction test | 80 |
| Automated Camunda customer order test | 60 |

The first stock reduction tested whether Worker B's Python function could directly retrieve and update a product created by Worker A.

The second stock reduction used a simulated customer order message through an isolated copy of Functionality B's BPMN process.

Both tests successfully updated the same product record while preserving its product ID and publication status.

The isolated test files are available in:

```text
integration-tests/worker-b/
```

The isolated process was used to avoid interfering with the original Functionality B workflow and other workers on the shared Camunda cluster.

### Integration Flow

```text
Worker A
    |
    | Creates and publishes product
    v
Shared SQLite Database
    |
    | Retrieves product using productId
    v
Worker B
    |
    | Updates stock and availability
    v
Shared SQLite Database
```

## 10. Testing and Results

The implementation was tested using live Camunda process instances, Python terminal output and SQLite database queries.

| Test Scenario | Result |
|---|---|
| Successful non-organic product publication | Passed |
| Missing mandatory information and correction | Passed |
| Invalid quantity and correction | Passed |
| Invalid availability dates and correction | Passed |
| Invalid food information and correction | Passed |
| Valid organic certification | Passed |
| Invalid organic certification and correction | Passed |
| Certification timeout and retry handling | Passed |
| Save listing as pending | Passed |
| Remove organic claim and publish | Passed |
| Shared database migration | Passed |
| Isolated Worker A and Worker B integration | Passed |

### A06 – Valid Organic Certification

- Product: Organic Apples A06
- Certificate: `ORG-001`
- Certification result: Valid
- Process instance key: `6755399498861100`
- Product ID: `P-6755399498861100`
- Final publication status: Published

The worker successfully validated the certificate, saved the product, published the listing and recorded a notification.

Relevant worker output:

```text
Certificate: ORG-001 Status: valid
Job result: {'certificationValid': True, 'certificationReason': 'valid'}
```

### A07 – Invalid Certification and Correction

- Initial certificate: `ORG-999`
- Initial result: Not found
- Corrected certificate: `ORG-001`
- Corrected result: Valid
- Process instance key: `6755399497143989`
- Final publication status: Published

The process correctly redirected the producer to the certification correction form before successfully verifying the corrected certificate.

### Certification Timeout – Save as Pending

- Certificate: `ORG-TIMEOUT`
- Verification attempts: 3
- Process instance key: `6755399497264813`
- Final publication status: Pending

The producer selected the option to save the product as pending verification. No publication notification was recorded.

### Certification Timeout – Publish as Non-Organic

- Certificate: `ORG-TIMEOUT`
- Verification attempts: 3
- Process instance key: `4503599683588929`
- Final publication status: Published
- Organic status: False

The producer selected the option to publish without the organic label. The worker removed the organic claim and successfully published the product.

### Testing Evidence

Testing evidence includes:

- Camunda Operate screenshots showing executed process paths.
- Process variables showing validation and certification results.
- Python terminal output showing completed jobs.
- SQLite queries confirming stored product information.
- Shared database integration results.

## 11. Database Verification

Run the following commands from the repository root.

### View product information

```bash
sqlite3 -readonly -header -column workers/products.db "SELECT productId, name, quantity, isOrganic, certificationNumber, certificationValid, status FROM products;"
```

### View publication notifications

```bash
sqlite3 -readonly -header -column workers/products.db "SELECT * FROM notifications;"
```

### Verify the A06 organic certification test

```bash
sqlite3 -readonly -header -column workers/products.db "SELECT productId, name, isOrganic, certificationNumber, certificationValid, status FROM products WHERE productId = 'P-6755399498861100';"
```

Expected values:

| Field | Expected Value |
|---|---|
| Product name | Organic Apples A06 |
| Organic status | 1 |
| Certificate number | ORG-001 |
| Certification valid | 1 |
| Publication status | published |

## 12. Security and Reliability

The implementation includes:

- OAuth authentication for Camunda API access.
- Access token caching to reduce unnecessary authentication requests.
- Environment variables for confidential credentials.
- Group-specific job types to reduce worker conflicts.
- Unique verification request IDs for message correlation.
- Input validation and error handling.
- Certification timeout and retry handling.
- Parameterised SQLite queries.

Local credentials, virtual environments and generated database files are excluded from version control.

## 13. Group Collaboration

The implementation was developed in coordination with other Group 32 members.

| Group Member | Collaboration Area |
|---|---|
| Arda | Shared database structure, product identifiers and Functionality B integration. |
| Ei | Camunda deployment, process variables and service integration. |
| Bertun | Camunda Forms, variable consistency and end-to-end testing. |
| Cem | Technical implementation details for traceability, stakeholder analysis and LESP evaluation. |

The worker provides the automated business logic required by the operational BPMN process and supports the wider group implementation.

## 14. Current Limitations and Future Improvements

The current implementation is a functional prototype developed for Sprint 3.

- Organic certification records are simulated rather than connected to a real certification authority.
- Producer notifications are recorded in the database rather than delivered through a real email service.
- SQLite is used as a lightweight local database for demonstration.
- Pending products require a future mechanism to resume certification verification.
- Integration testing was completed using an isolated copy of Functionality B. The original combined workflow requires final group verification.
- Inventory operations should consistently distinguish published products from pending products.
- Future improvements could include stronger concurrent database update handling and more comprehensive API failure recovery.
- The 10-second certification timeout is intended for demonstration rather than production use.

## 15. Version Control

The implementation was developed on the following branch:

```text
sprint3-worker-a
```

After implementation and testing, the Python worker, updated BPMN diagram, Camunda Forms, shared database implementation and integration test files were merged into the main branch.

**Pull Request:**

[Sprint 3 – Worker A Automation and Shared Database Integration](https://github.com/EiThant/Food-Marketplace/pull/1)

## 16. Author

- **Developer:** (Aye Thiri Mon)
- **Group:** 32
- **Project:** Bristol Regional Food Network – Digital Marketplace
- **Functionality:** Product Listing and Validation
- **Sprint:** 3
- **University:** UWE Bristol