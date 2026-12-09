# Operational BPMN – Product Listing and Validation

## 1. Overview

This operational BPMN diagram was developed for the Bristol Regional Food Network (BRFN) Digital Marketplace project by Group 32.

It represents Functionality A of Use Case 1: Producer Product Listing and Inventory Management.

The purpose of this process is to allow local food producers to submit product listings while ensuring that product information, pricing, stock quantities, availability dates, food information and organic certification are validated before publication.

The operational process combines human interaction through Camunda Forms with automated business logic implemented using Python job workers.

The process was developed using BPMN 2.0 and implemented as an executable workflow in Camunda 8.

## 2. Process Objectives

The main objectives of the operational process are to:

- Allow producers to submit new product listings.
- Ensure mandatory product information is complete.
- Validate product prices and stock quantities.
- Validate seasonal availability dates.
- Check food information and relevant food safety dates.
- Verify organic certification claims.
- Allow producers to correct invalid information.
- Handle certification verification failures and timeouts.
- Store validated products in a shared database.
- Publish successfully validated products.
- Notify producers when their products have been published.
- Support integration with Functionality B: Inventory and Seasonal Availability Management.

## 3. Technologies and Tools

- BPMN 2.0
- Camunda 8 Web Modeler
- Camunda Tasklist
- Camunda Operate
- Camunda Forms
- Python
- REST API
- OAuth 2.0
- FEEL expressions
- SQLite
- Git and GitHub

## 4. BPMN Process Information

| Property | Value |
|---|---|
| Project | Bristol Regional Food Network Digital Marketplace |
| Group | 32 |
| Use Case | UC1 – Producer Product Listing and Inventory Management |
| Functionality | A – Product Listing and Validation |
| BPMN file | `Product_Listing_Operatiojna.bpmn` |
| Main process ID | `Process_1yxemn7` |
| External certification process ID | `Process_1lbfd9e` |
| Process engine | Camunda 8 |
| Process type | Executable BPMN |
| Implementation stage | Sprint 3 |

## 5. Participants and Responsibilities

The BPMN diagram uses pools and lanes to distinguish responsibilities between the different participants.

### 5.1 Producer

The producer is responsible for submitting product information and correcting any information that fails validation.

The producer interacts with the process through user tasks and Camunda Forms.

Responsibilities include:

- Entering product details.
- Providing mandatory information.
- Correcting invalid prices or quantities.
- Correcting availability dates.
- Correcting food information.
- Providing or correcting organic certification details.
- Selecting an alternative publication option when certification cannot be verified.

### 5.2 Marketplace System

The marketplace system is responsible for automatically processing and validating product information.

Responsibilities include:

- Mandatory field validation.
- Price and quantity validation.
- Availability date validation.
- Food information validation.
- Requesting organic certification verification.
- Handling verification results.
- Managing certification timeouts and retries.
- Saving product information.
- Publishing validated listings.
- Recording publication notifications.

These responsibilities are implemented using Python job workers and FEEL expressions.

### 5.3 External Certification Service

The external certification service represents a separate participant responsible for verifying organic certification claims.

It receives certification verification requests from the marketplace, checks the submitted certificate number and returns the verification result.

For Sprint 3, this service is simulated using Python and predefined certification records rather than a live certification authority.

## 6. BPMN Modelling Elements

The operational diagram uses the following BPMN elements.

| BPMN Element | Purpose |
|---|---|
| Start Event | Initiates the product listing process. |
| User Task | Allows producers to enter or correct information. |
| Service Task | Executes automated business logic through Python workers. |
| Send Task | Publishes messages between process participants. |
| Receive Task | Waits for an external verification result. |
| Script Task | Updates the certification retry counter using FEEL. |
| Exclusive Gateway | Selects a process path based on validation results or producer decisions. |
| Message Start Event | Starts the external certification process when a request is received. |
| Boundary Timer Event | Handles certification verification timeouts. |
| Sequence Flow | Defines execution order within a process. |
| Message Flow | Represents communication between separate participants. |
| End Event | Represents the completion of a process outcome. |
| Pool | Represents an independent process participant. |
| Lane | Separates responsibilities within a participant. |

## 7. Main Process Workflow

The normal product listing process follows the sequence below.

1. The producer starts the product listing process.
2. The producer enters product details using a Camunda Form.
3. The marketplace checks mandatory fields.
4. The marketplace validates price and quantity.
5. The marketplace validates availability dates.
6. The marketplace checks food information.
7. The process determines whether organic certification is claimed.
8. If organic certification is claimed, the marketplace requests verification from the external certification service.
9. The marketplace receives and evaluates the certification result.
10. Validated product information is saved to the shared SQLite database.
11. The product listing is published.
12. A publication notification is recorded.
13. The process reaches the Product Published end event.

If any validation fails, the process redirects the producer to the relevant correction task before continuing.

### Simplified Process Flow

```text
Start
  |
Enter product details
  |
Check mandatory fields
  |
Validate price and quantity
  |
Validate availability dates
  |
Check food information
  |
Organic certification claimed?
  |
  +-- No -----------------------------+
  |                                   |
  +-- Yes                             |
       |                              |
       Request certification          |
       |                              |
       Receive certification result   |
       |                              |
       Certification valid?           |
       |                              |
       +-- No --> Correction loop    |
       |                              |
       +-- Yes -----------------------+
                                      |
                              Save validated product
                                      |
                              Publish product listing
                                      |
                              Notify producer
                                      |
                              Product published
```

The simplified flow illustrates the normal publication and certification correction paths. The complete BPMN diagram also includes timeout, retry and alternative publication paths.

## 8. User Tasks

The operational process contains seven producer-facing user tasks.

| User Task | Responsibility |
|---|---|
| Enter product details | Allows the producer to submit a new product listing. |
| Complete missing information | Allows the producer to provide missing mandatory information. |
| Correct price or quantity | Allows the producer to correct invalid pricing or stock quantities. |
| Correct availability dates | Allows the producer to correct the product availability period. |
| Correct food information | Allows the producer to correct invalid food-related information. |
| Correct certification information | Allows the producer to correct an invalid organic certificate. |
| Choose how to proceed | Allows the producer to select an alternative outcome after certification verification times out. |

The user tasks are connected to Camunda Forms, allowing producers to interact with the workflow without manually executing automated service tasks.

Producer-facing user tasks are configured with the `producers` candidate group.

## 9. Automated Tasks and Python Worker Integration

The operational process contains 12 Python job handlers and one FEEL script task across the main marketplace process and the external certification process.

All Python job types use the `brfn-group32-` prefix to reduce conflicts with other groups using the shared university Camunda cluster.

| BPMN Task | Camunda Job Type |
|---|---|
| Check mandatory fields | `brfn-group32-check-mandatory-fields` |
| Validate price and quantity | `brfn-group32-validate-price-quantity` |
| Validate availability dates | `brfn-group32-validate-availability-dates` |
| Check food information | `brfn-group32-check-food-information` |
| Save validated product | `brfn-group32-save-validated-product` |
| Publish product listing | `brfn-group32-publish-product-listing` |
| Notify producer of publication | `brfn-group32-notify-producer-publication` |
| Request certification verification | `brfn-group32-request-certification-verification` |
| Check certification record | `brfn-group32-check-certification-record` |
| Return verification result | `brfn-group32-return-certification-result` |
| Save listing as pending | `brfn-group32-save-listing-pending` |
| Remove organic claim | `brfn-group32-remove-organic-claim` |

The Python worker activates available jobs through the Camunda REST API, executes the corresponding business logic and returns the resulting process variables.

Camunda then evaluates the relevant gateway conditions and continues the process.

The worker implementation is documented separately in:

[Functionality A Python Worker README](../worker-a/README.md)

## 10. Exclusive Gateways and Decision Logic

Exclusive gateways are used to determine the next process path based on validation results and producer decisions.

| Decision | Relevant Process Variable | Expected Behaviour |
|---|---|---|
| Mandatory fields complete? | `mandatoryFieldsComplete` | Continue if complete; otherwise request missing information. |
| Price and quantity valid? | `priceQuantityValid` | Continue if valid; otherwise request corrections. |
| Availability dates valid? | `availabilityDatesValid` | Continue if valid; otherwise request corrected dates. |
| Food information acceptable? | `foodInformationAcceptable` | Continue if acceptable; otherwise request corrections. |
| Organic certification claimed? | `organicClaimed` | Request certification verification if true; otherwise continue to publication. |
| Certification valid? | `certificationValid` | Continue to publication if valid; otherwise request corrected certification information. |
| Retry allowed? | `retryCount` | Retry verification while the counter is below three. |
| Publish as non-organic? | `publishChoice` | Remove the organic claim and publish, or save the listing as pending. |

### Example FEEL Conditions

Successful certification:

```feel
= certificationValid = true
```

Unsuccessful certification:

```feel
= certificationValid = false
```

Retry verification:

```feel
= retryCount < 3
```

Retry limit reached:

```feel
= retryCount >= 3
```

Publish without the organic label:

```feel
= publishChoice = "nonOrganic"
```

Save as pending:

```feel
= publishChoice = "pending"
```

These conditions allow the process engine to make decisions automatically using variables returned by the Python worker or submitted through Camunda Forms.

## 11. Product Validation and Correction Loops

The operational BPMN diagram contains correction loops to prevent invalid product information from reaching the publication stage.

### 11.1 Mandatory Information Validation

The worker checks whether the required product information has been provided.

If information is missing, the process redirects the producer to the Complete Missing Information user task.

After the producer submits the corrected information, validation is performed again.

### 11.2 Price and Quantity Validation

The worker checks whether the submitted price and quantity satisfy the implemented validation rules.

Invalid values are returned to the producer for correction before the process continues.

### 11.3 Availability Date Validation

The worker checks whether the product availability period is valid.

If the availability dates are inconsistent, the producer is asked to correct them.

This supports seasonal product management and prevents invalid availability periods.

### 11.4 Food Information Validation

The worker checks relevant food information, including product origin, allergen information and the relationship between harvest and best-before dates where applicable.

If the information is unacceptable, the producer must correct it before publication.

### 11.5 Organic Certification Validation

If the producer claims that a product is organic, the marketplace requests certification verification.

An invalid or unrecognised certificate redirects the producer to the Correct Certification Information user task.

The corrected certificate is then submitted for verification again.

These correction loops improve data quality while allowing producers to correct mistakes without restarting the entire listing process.

## 12. External Certification Service

The external certification service is modelled as a separate executable BPMN process.

This demonstrates communication between independent process participants using asynchronous messages.

### Certification Verification Workflow

1. The marketplace publishes a certification verification request.
2. The external certification process starts when the request is received.
3. The external certification worker checks the submitted certificate number.
4. The worker determines whether the certificate is valid.
5. The external certification service publishes the verification result.
6. The marketplace receives the result.
7. The marketplace evaluates the certification result and selects the appropriate process path.

### Message Definitions

| Message | Purpose |
|---|---|
| `BRFNGroup32CertificationVerificationRequested` | Sends a verification request to the external certification service. |
| `BRFNGroup32CertificationResultReceived` | Returns the verification result to the marketplace process. |

### Message Correlation

The process uses a unique `verificationRequestId` for each certification verification attempt.

Example:

```text
V-6755399498861585
```

The receive task uses the following correlation key expression:

```feel
= verificationRequestId
```

This ensures that the verification result is associated with the appropriate request and process instance.

Using a unique identifier for each attempt also reduces the risk of a previous verification result being incorrectly associated with a later attempt.

### Simulated Certification Records

| Certificate Number | Verification Result |
|---|---|
| `ORG-001` | Valid |
| `ORG-002` | Valid |
| `ORG-003` | Expired |
| `ORG-999` | Not found |

These records are used for demonstration and testing purposes only.

## 13. Certification Timeout and Retry Handling

The external certification service may fail to return a response.

To prevent the process from waiting indefinitely, an interrupting boundary timer event is attached to the Receive Certification Result task.

### Timer Configuration

```text
PT10S
```

This represents a timeout duration of 10 seconds.

The short timeout is used to demonstrate and test exception handling during Sprint 3.

### Retry Counter

When a timeout occurs, the Record Verification Timeout script task increments the `retryCount` variable using FEEL.

```feel
if retryCount = null then 1 else retryCount + 1
```

The Retry Allowed gateway then determines whether another verification attempt should be made.

| Retry Count | Behaviour |
|---|---|
| 1 | Retry certification verification. |
| 2 | Retry certification verification. |
| 3 | Stop retrying and ask the producer how to proceed. |

The process allows a maximum of three consecutive timed-out verification attempts, including the initial attempt.

### Alternative Publication Options

After the timeout limit is reached, the producer is presented with two options.

#### Option 1 – Publish as Non-Organic

The marketplace removes the organic claim and associated certification information.

The product is then saved and published without an organic label.

A publication notification is recorded.

#### Option 2 – Save as Pending

The marketplace saves the product with a pending publication status.

The product is not published and no publication notification is recorded.

A future workflow would be required to resume certification verification for pending products.

### Simplified Timeout Flow

```text
Request certification verification
              |
Receive certification result
              |
        Timeout occurs
              |
     Increment retryCount
              |
       Retry allowed?
              |
       +-- Yes --> Request verification again
       |
       +-- No
            |
      Choose how to proceed
            |
            +-- Publish as non-organic
            |        |
            |   Remove organic claim
            |        |
            |   Save and publish product
            |
            +-- Save as pending
                     |
                Save pending product
                     |
                  End process
```

## 14. Process Variables

Process variables are used to exchange information between Camunda Forms, Python workers, gateways and the external certification process.

### Product Information Variables

| Variable | Purpose |
|---|---|
| `productId` | Unique product identifier. |
| `productName` | Name of the submitted product. |
| `description` | Product description. |
| `category` | Product category. |
| `price` | Product price. |
| `quantity` | Product stock quantity. |
| `farmOrigin` | Product origin. |
| `allergens` | Allergen information. |
| `harvestDate` | Product harvest date. |
| `bestBeforeDate` | Product best-before date. |
| `availabilityStart` | Beginning of the availability period. |
| `availabilityEnd` | End of the availability period. |

### Validation Variables

| Variable | Purpose |
|---|---|
| `mandatoryFieldsComplete` | Indicates whether mandatory information is complete. |
| `missingFields` | Contains missing mandatory field names. |
| `priceValid` | Indicates whether the price is valid. |
| `quantityValid` | Indicates whether the quantity is valid. |
| `priceQuantityValid` | Combined price and quantity validation result. |
| `availabilityDatesValid` | Indicates whether availability dates are valid. |
| `foodInformationAcceptable` | Indicates whether food information is acceptable. |
| `foodInformationErrors` | Contains food information validation errors. |

### Certification Variables

| Variable | Purpose |
|---|---|
| `organicClaimed` | Indicates whether the producer claims organic certification. |
| `organicCertificateNumber` | Certificate number submitted by the producer. |
| `verificationRequestId` | Unique certification request identifier. |
| `certificationValid` | Indicates the certification verification result. |
| `certificationReason` | Explains the certification verification result. |
| `certificationResultSent` | Indicates that the verification result has been published. |
| `retryCount` | Counts certification verification timeouts. |
| `publishChoice` | Stores the producer's alternative publication decision. |
| `pendingVerification` | Indicates whether the product is pending verification. |
| `organicClaimRemoved` | Indicates whether the organic claim has been removed. |

### Publication Variables

| Variable | Purpose |
|---|---|
| `productSaved` | Indicates whether product information has been saved. |
| `productPublished` | Indicates whether the product has been published. |
| `productStatus` | Stores the current publication status. |
| `notificationRecorded` | Indicates whether a publication notification has been recorded. |
| `notificationMessage` | Contains the producer notification message. |

Consistent variable naming is important because incorrect variable names can cause gateway conditions or worker operations to behave incorrectly.

For example, the certification correction form uses `organicCertificateNumber` so that the corrected certificate replaces the previously submitted value.

## 15. Camunda Forms Integration

Camunda Forms provide the user interface for producer-facing tasks.

The forms allow producers to:

- Submit new product information.
- Correct missing or invalid information.
- Correct organic certification details.
- Select an alternative publication option after verification timeouts.

Form fields are connected to process variables through their field keys.

The initial product listing form includes information such as:

- Product name.
- Product description.
- Product category.
- Price.
- Quantity.
- Farm origin.
- Allergen information.
- Availability dates.
- Harvest date.
- Best-before date.
- Organic certification claim.
- Organic certificate number.

Conditional form visibility is used to display organic certification information when the producer claims that the product is organic.

The alternative publication form provides the following values:

| Producer Selection | Process Variable Value |
|---|---|
| Publish without the organic label | `nonOrganic` |
| Save as pending verification | `pending` |

These values are stored in the `publishChoice` variable and evaluated by the relevant exclusive gateway.

## 16. Shared Database Integration

The operational process is integrated with a shared SQLite database.

The database is located at:

```text
workers/products.db
```

After successful validation, the Save Validated Product service task stores the product information in the database.

The Publish Product Listing service task then updates the product status to `published`.

The Notify Producer of Publication service task records a notification in the notifications table.

### Process Variable and Database Field Mapping

| Camunda Variable | SQLite Field |
|---|---|
| `productId` | `productId` |
| `productName` | `name` |
| `description` | `description` |
| `category` | `category` |
| `price` | `price` |
| `quantity` | `quantity` |
| `farmOrigin` | `farmOrigin` |
| `allergens` | `allergens` |
| `harvestDate` | `harvestDate` |
| `bestBeforeDate` | `bestBefore` |
| `availabilityStart` | `availableFrom` |
| `availabilityEnd` | `availableUntil` |
| `organicClaimed` | `isOrganic` |
| `organicCertificateNumber` | `certificationNumber` |
| `certificationValid` | `certificationValid` |
| `productStatus` | `status` |

The database supports publication statuses including:

- `pending`
- `published`
- `rejected`

Publication status is separate from stock and seasonal availability.

SQLite was selected as a lightweight solution to demonstrate shared data integration without requiring a separate database server.

## 17. Integration with Functionality B

Functionality A is responsible for creating and publishing validated product listings.

Functionality B is responsible for managing product inventory and seasonal availability.

Both functionalities use a shared database structure and consistent product identifiers.

### Integration Workflow

```text
Functionality A
Product Listing and Validation
              |
              | Creates validated product
              v
      Shared SQLite Database
              |
              | Retrieves product by productId
              v
Functionality B
Inventory and Seasonal Availability
              |
              | Updates stock and availability
              v
      Shared SQLite Database
```

An integration test was conducted using a product called Fresh Spinach.

| Operation | Quantity |
|---|---:|
| Initial product publication through Functionality A | 100 |
| Direct Worker B stock reduction test | 80 |
| Automated Camunda customer order simulation | 60 |

The integration test demonstrated that product information created through Functionality A could be retrieved and updated by Functionality B.

The automated customer order simulation used an isolated copy of Functionality B's BPMN process to avoid interfering with other workers on the shared Camunda cluster.

The original combined workflow remains subject to final group integration verification.

## 18. Deployment and Execution

### Step 1 – Open the BPMN Diagram

Open the following BPMN file in Camunda Modeler:

```text
Product Listing Operational BPMN/Product_Listing_Operatiojna.bpmn
```

### Step 2 – Configure the Camunda Cluster

Select the appropriate Group 32 deployment environment on the university Camunda cluster.

Ensure that the cluster is active and accessible.

### Step 3 – Deploy the Forms

Deploy the required Camunda Forms and ensure that the producer-facing user tasks reference the correct form IDs.

### Step 4 – Deploy the BPMN Diagram

Deploy the operational BPMN diagram, including the executable external certification process.

Check that the deployment is successful.

### Step 5 – Start the Python Worker

From the repository root, run:

```bash
cd worker-a
source .venv/bin/activate
python product_listing_worker.py
```

The Python environment and Camunda credentials must already be configured.

For installation and configuration instructions, refer to:

[Python Worker A README](../worker-a/README.md)

### Step 6 – Start a Process Instance

1. Open Camunda Tasklist.
2. Navigate to Processes.
3. Locate the Product Listing and Validation process using its process ID:

```text
Process_1yxemn7
```

4. Start a new process instance.
5. Open the Enter Product Details user task.
6. Assign the task to yourself if required.
7. Complete the product listing form.
8. Submit the form.

The Python worker will automatically execute the service tasks as they become available.

### Step 7 – Monitor the Process

Open Camunda Operate to monitor:

- Active process instances.
- Completed process instances.
- Executed BPMN paths.
- Process variables.
- Validation results.
- Certification results.
- Incidents and failed jobs.

When testing a newly deployed BPMN version, start a new process instance. Existing process instances generally continue using the process definition version on which they were started unless explicitly migrated.

## 19. Testing and Validation

The operational BPMN process was tested using live Camunda process instances, Python worker execution and SQLite database verification.

### Functional Test Scenarios

| Test Scenario | Expected Behaviour | Result |
|---|---|---|
| Valid non-organic product | Product is saved and published. | Passed |
| Missing mandatory information | Producer is redirected to the correction task. | Passed |
| Invalid price or quantity | Producer is redirected to the correction task. | Passed for invalid quantity |
| Invalid availability dates | Producer is asked to correct the dates. | Passed |
| Invalid food information | Producer is asked to correct the food information. | Passed |
| Valid organic certification | Certificate is accepted and product is published. | Passed |
| Invalid organic certification | Producer is asked to correct the certificate. | Passed |
| Certification timeout | Verification is retried until the retry limit is reached. | Passed |
| Save listing as pending | Product is stored without publication. | Passed |
| Publish as non-organic | Organic claim is removed and product is published. | Passed |
| Shared database integration | Worker B retrieves and updates a product created by Worker A. | Passed |
| Isolated Camunda integration | Simulated customer order automatically updates stock. | Passed |

### A06 – Valid Organic Certification

This test verifies that a valid organic certificate allows the product to proceed directly to publication.

| Property | Value |
|---|---|
| Product | Organic Apples A06 |
| Certificate | `ORG-001` |
| Certification result | Valid |
| Process instance key | `6755399498861100` |
| Product ID | `P-6755399498861100` |
| Final status | Published |
| Result | Passed |

Relevant Python worker output:

```text
Certificate: ORG-001 Status: valid
Job result: {'certificationValid': True, 'certificationReason': 'valid'}
```

The process successfully completed certification verification, database storage, product publication and notification recording.

### A07 – Invalid Certification and Correction

This test verifies that the process redirects the producer to the certification correction task when an invalid certificate is submitted.

| Property | Value |
|---|---|
| Initial certificate | `ORG-999` |
| Initial result | Not found |
| Corrected certificate | `ORG-001` |
| Corrected result | Valid |
| Process instance key | `6755399497143989` |
| Final status | Published |
| Result | Passed |

The process correctly returned the producer to the certification correction task and continued to publication after successful verification.

### Certification Timeout – Save as Pending

| Property | Value |
|---|---|
| Test certificate | `ORG-TIMEOUT` |
| Verification attempts | 3 |
| Producer decision | Save as pending |
| Process instance key | `6755399497264813` |
| Final status | Pending |
| Result | Passed |

The product was saved without publication after the maximum number of verification attempts was reached.

### Certification Timeout – Publish as Non-Organic

| Property | Value |
|---|---|
| Test certificate | `ORG-TIMEOUT` |
| Verification attempts | 3 |
| Producer decision | Publish as non-organic |
| Process instance key | `4503599683588929` |
| Final status | Published |
| Organic status | False |
| Result | Passed |

The process removed the organic claim and successfully published the product without an organic label.

### Testing Evidence

Testing evidence includes:

- Camunda Operate screenshots.
- Completed BPMN execution paths.
- Process variable values.
- Python terminal output.
- SQLite database records.
- Certification verification results.
- Integration test results.

The screenshots and test results support the group's formal Sprint 3 testing documentation.

## 20. Design Decisions and Justification

### Separation of Responsibilities

Pools and lanes were used to distinguish responsibilities between producers, the marketplace system and the external certification service.

This improves process readability and makes responsibility allocation clearer.

### Automation of Business Logic

Service tasks were connected to Python job workers to automate validation, certification and database operations.

This reduces unnecessary manual intervention and supports consistent execution of business rules.

### Correction Loops

Correction loops allow producers to resolve invalid information without restarting the entire process.

This improves usability and supports data quality.

### Asynchronous Certification Verification

Message-based communication was selected because the external certification service represents an independent participant.

This separates the marketplace process from the certification process and demonstrates asynchronous process integration.

### Timeout and Retry Handling

A boundary timer event and retry counter were introduced to prevent indefinite waiting when the external certification service does not respond.

The alternative publication options allow the process to reach a controlled outcome instead of remaining blocked.

### Shared Database

SQLite was introduced to demonstrate integration between product listing and inventory management.

Although a database was not mandatory for Sprint 3, the shared database provides practical evidence of data exchange between the two functionalities.

### Group-Specific Job Types

The `brfn-group32-` prefix was introduced to reduce the risk of job conflicts on the shared university Camunda cluster.

This helps ensure that the Python worker processes the jobs intended for Group 32.

## 21. Legal, Ethical, Social and Professional Considerations

The operational process supports several relevant LESP considerations.

### Legal Considerations

- Food information and allergen validation support accurate product information.
- Organic certification verification reduces the risk of misleading organic claims.
- The process prevents products with unresolved validation errors from following the normal publication path.

These controls support compliance objectives but do not independently guarantee legal or regulatory compliance.

### Ethical Considerations

- Producers are given an opportunity to correct mistakes.
- Unverified organic claims are not automatically accepted.
- Producers are informed of alternative options when verification is unavailable.

### Social Considerations

- The marketplace supports local food producers.
- Clear correction forms reduce unnecessary barriers to product publication.
- Accurate product information supports informed consumer decisions.

### Professional Considerations

- BPMN 2.0 provides a structured process modelling approach.
- Consistent variable names support integration and maintainability.
- Confidential Camunda credentials are stored outside version control.
- GitHub provides version control and contribution traceability.
- Testing evidence supports accountability and implementation verification.

The operational process supports the wider group's LESP analysis and traceability documentation.

## 22. Development Across Sprints

### Sprint 1

- Identified the relevant use case and business requirements.
- Established the scope of product listing and inventory management.
- Supported the development of the product backlog and strategic process understanding.

### Sprint 2

- Developed the operational BPMN diagram for Functionality A.
- Defined producer and marketplace responsibilities.
- Modelled product validation activities.
- Introduced correction loops and decision gateways.
- Modelled communication with the external certification service.
- Supported Camunda Forms and executable process configuration.

### Sprint 3

- Connected automated BPMN tasks to Python job handlers.
- Implemented Camunda REST API integration.
- Implemented OAuth authentication.
- Implemented organic certification message communication.
- Configured certification timeout and retry handling.
- Implemented pending and non-organic publication paths.
- Integrated the operational process with SQLite.
- Tested validation, certification and publication scenarios.
- Conducted integration testing with Functionality B.
- Collected execution evidence using Camunda Operate.
- Synchronised the tested BPMN diagram and forms with GitHub.

## 23. Current Limitations

The operational BPMN diagram represents a functional academic prototype rather than a production-ready marketplace system.

Current limitations include:

- The external certification service uses simulated certification records.
- The certification timeout is configured for demonstration purposes.
- Publication notifications are recorded locally rather than sent through a live email service.
- SQLite is used as a local database rather than a central production database.
- Pending listings do not automatically resume certification verification.
- Product publication is represented by a database status update rather than a complete customer-facing marketplace interface.
- The original Functionality B workflow requires final combined integration verification.
- The implemented validation rules do not represent a complete food safety or regulatory compliance assessment.

## 24. Future Improvements

Potential improvements include:

- Integration with a real organic certification authority.
- Integration with a customer-facing marketplace application.
- Automated email notifications.
- A dedicated workflow for reviewing pending product listings.
- Configurable certification timeout durations.
- More comprehensive error handling and incident recovery.
- Improved concurrent database operations.
- Migration to a central database such as PostgreSQL.
- Additional automated regression testing.
- More comprehensive role-based access control.
- Full end-to-end integration between the original Functionality A and Functionality B workflows.

## 25. Group Collaboration

The operational process was developed as part of a collaborative group project.

| Group Member | Contribution Area |
|---|---|
| Rena | Functionality A operational BPMN, Python job worker, certification workflow, shared database integration and technical testing. |
| Arda | Functionality B operational BPMN, inventory management worker and shared database integration. |
| Ei | Camunda deployment, gateway configuration, process variables and service integration. |
| Bertun | Camunda Forms, user task configuration, testing and project documentation. |
| Cem | i* models, stakeholder analysis, LESP analysis and traceability documentation. |

The operational BPMN diagram connects the group's business requirements, process models, forms, automated services and testing activities.

## 26. Version Control

The operational BPMN diagram and associated Python implementation were maintained using Git and GitHub.

The Sprint 3 implementation was developed on:

```text
sprint3-worker-a
```

The tested operational BPMN diagram, Python worker, Camunda Forms, database implementation and integration test files were subsequently merged into the main branch.

### Repository

https://github.com/EiThant/Food-Marketplace

### Pull Request

[Sprint 3 – Worker A Automation and Shared Database Integration](https://github.com/EiThant/Food-Marketplace/pull/1)

### Related Documentation

- [Python Worker A README](../worker-a/README.md)
- [Worker B Implementation](../workers/functionality_b/)
- [Worker A and Worker B Integration Tests](../integration-tests/worker-b/)

## 27. Conclusion

The operational BPMN diagram provides an executable representation of the Product Listing and Validation functionality for the Bristol Regional Food Network Digital Marketplace.

The implementation demonstrates the integration of BPMN process modelling, human interaction, automated Python services, asynchronous message communication, exception handling and shared database operations.

Testing demonstrated that the process can successfully validate product information, handle incorrect information, verify simulated organic certificates, manage certification timeouts and publish validated product listings.

The shared database integration also demonstrated how Functionality A can support inventory management activities performed by Functionality B.

## 28. Author

- **Developer:** Aye Thiri Mon
- **Group:** 32
- **University:** UWE Bristol
- **Project:** Bristol Regional Food Network – Digital Marketplace
- **Use Case:** Producer Product Listing and Inventory Management
- **Functionality:** A – Product Listing and Validation
- **Deliverable:** Operational BPMN Diagram
- **Implementation Stage:** Sprint 2
