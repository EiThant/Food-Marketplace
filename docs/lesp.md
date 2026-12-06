# Legal, Ethical, Social and Professional (LESP) Evaluation

Group 32 · Bristol Regional Food Network · Sprint 3

Owner: Cem Basogul

This evaluation covers our two functionalities: **A – Product Listing & Validation** and **B – Inventory & Seasonal Availability**. Each issue is linked to the stakeholder goal it comes from (i* models), the process step that handles it (operational BPMN), and the design decision in Camunda. Requirement IDs (R1–R13) refer to [`docs/traceability.md`](traceability.md). Each section ends with what the design does well and where it falls short.

---

## Summary

| # | Issue | Type | Stakeholder goal (i*) | Where it is handled | Main gap |
|---|---|---|---|---|---|
| 1 | Allergen information | Legal | Accurate allergen information (Customer → Producer) | A: Check food information, Correct food information (R12) | Allergens are free text, so the check cannot confirm all 14 were considered |
| 2 | Organic claims | Legal | Trustworthy listings; Verify organic certification | A: certification check, timeout path, remove organic claim (R3, R9, R13) | No re-check when a certificate expires |
| 3 | Accurate availability | Legal | Accurate product availability; Overselling prevented | B: Stock above zero?, Within season?, Daily season check (R7, R8, R10) | Season end can be caught up to a day late; two orders at the same moment can both take the last item |
| 4 | Personal data | Legal | Personal data protected; Traceable order records | Camunda process variables; producer notifications | Variables are visible in Operate; retention not documented |
| 5 | Fairness to producers | Ethical / Legal | Fair treatment of producers; Transparent commission | Correction tasks; producer notifications; automatic re-activation (R4, R7, R11) | A's product form does not show why a correction is needed; re-activation happens without telling the producer |
| 6 | Human control over automation | Ethical | Listing continuity during outages | A: Choose how to proceed after the third attempt (R9) | 10-second timeout suits testing, not real use |
| 7 | Digital inclusion and community impact | Social | Low admin burden; Accurate allergen information | Required fields, field help text, correction tasks named after the problem | No accessibility testing yet |
| 8 | Professional practice | Professional | – | Public repo, job worker credentials, simulated service, AI use | Repo is still public |

---

## Legal

### 1. Allergen information

**Requirement.** Article 14 of Regulation (EU) No 1169/2011, in its UK version, covers food sold by distance communication. For prepacked food, mandatory food information "shall be available before the purchase is concluded", and "all mandatory particulars shall be available at the moment of delivery" (Art. 14(1)). Article 14(2) applies the same rule to the particulars required for non-prepacked food (Regulation (EU) No 1169/2011, Art. 14). The Food Standards Agency confirms that food law requires 14 allergens to be declared, for both prepacked and non-prepacked food, and that for food sold online or by phone, allergen information must be provided "before the purchase of the food is completed" and "when the food is delivered" (Food Standards Agency, 2026).

**Link to our models.** In the i* SD model the Customer depends on the Producer for *Accurate allergen information*. In Functionality A the Producer enters allergens in *Enter product details* (a required field); the platform runs *Check food information* (job `brfn-group32-check-food-information`) and, if the information is not acceptable, sends the producer to *Correct food information* before the listing can go further.

**Evaluation.** The design covers the "before purchase" part: a listing cannot reach publication without passing the food information check, and the allergens field is required, with a note asking the producer to enter "None" if there are no known allergens, so an answer is always given. Two limits remain. First, `allergens` is free text, so the check can confirm that something was entered but not that each of the 14 allergens was considered; a checklist of the 14 allergens in the form would make the check reliable. Second, information "at delivery" belongs to order fulfilment (Use Case 2), which we have not implemented. The platform can only pass on what the producer declares, which is why the i* model places this dependency directly between Customer and Producer.

### 2. Organic claims

**Requirement.** In the UK a business must be certified by an approved UK organic control body to sell or advertise products as organic, and stating "organic" in labelling or advertising material for a product that has not been inspected and certified is against the law. Labels must include the code number of the control body, in the format GB-ORG-XX for products labelled in Great Britain (Department for Environment, Food & Rural Affairs, 2025).

**Link to our models.** The SR model has *Organic claim handled* with two alternatives: *Verify via certification service* (makes *Trustworthy listings*) or *Hold listing until service is back* (helps *Listing continuity during outages*). Functionality A implements both: *Request certification verification* → *Receive certification result* → *Certification valid?* (R3). If no result arrives within 10 seconds (boundary timer `PT10S`), the request is sent again while `retryCount < 3`, so there are at most three attempts in total. After that, the producer chooses to keep the listing pending or to publish it without the organic claim (R9, R13).

**Evaluation.** This is the strongest part of the design. Every path to *Save validated product* either passes *Certification valid?*, has no organic claim, or goes through *Remove organic claim*, so a listing is never published as organic without a successful check, and a service outage never leads to an unverified organic claim. Two gaps remain. First, *Correct certification information* asks for the certification body as free text, while labels must show the control body's code number; asking for the code (GB-ORG-XX) would match the labelling rule. Second, a certificate is checked only once, when the product is listed. A scheduled re-check before the expiry date (like the daily season check in Functionality B) would stop expired claims staying live. The certification service itself is simulated: the External Certification Service process checks a fictional registry in Worker A (`ORG-001` and `ORG-002` valid, `ORG-003` expired), so the check shows the process, not a real lookup. An expired certificate is treated as invalid, but the expiry date the producer enters is not compared with today's date.

### 3. Accurate availability and misleading information

**Requirement.** Since April 2025 the unfair commercial practices provisions of the Digital Markets, Competition and Consumers Act 2024 replace and update the Consumer Protection from Unfair Trading Regulations 2008, and the CMA can fine businesses up to 10% of their global turnover for breaking consumer law (Competition and Markets Authority, 2025). Showing products as available when they are not, or making organic claims that are not true, risks misleading consumers.

**Link to our models.** The Customer depends on the Platform for *Accurate product availability*, and the Producer depends on it for *Overselling prevented*. Functionality B hides a product when stock reaches zero (*Stock above zero?* → *Mark product unavailable*, R7), checks the season dates whenever stock changes (*Within season?*) and once a day (*Daily season check*, R8), and reduces stock when an order is confirmed (R10).

**Evaluation.** Availability is controlled by process rules rather than by the producer remembering to update it, which lowers the risk of misleading customers. Two limits. First, if stock does not change, the end of a season is only caught by the daily check (`R/P1D`), so a product can stay visible for up to a day after its season ends. Second, stock is reduced only after Order Management (Use Case 2) has confirmed an order, so stopping two customers from buying the last item depends on the stock check at checkout (*Check stock availability* in the i* model), which is not part of Task 1. The `reduce-stock` worker never lets stock fall below 0, and at 0 the product is hidden, but it reads the quantity before it opens its write transaction, so two orders at the same moment could both be accepted. The integration README lists concurrent stock updates as further work.

### 4. Personal data

**Requirement.** Under the UK GDPR data minimisation principle, personal data must be "adequate, relevant and limited to what is necessary" for its purpose, and the ICO's checklist expects organisations to review the data they hold periodically and delete anything they do not need (Information Commissioner's Office, no date).

**Link to our models.** The i* SR model shows a tension: *Trace affected orders* helps *Rapid incident response* but hurts *Customer data privacy*, and the Customer depends on the Platform for *Personal data protected*. Our two functionalities handle product data rather than customer data. The field closest to personal data is `farmOrigin`: for a sole trader, a farm name or location can identify a person. Both notification workers are simulated: they save a message per product in the `notifications` table of the shared SQLite database, so no contact details are collected yet. The database file (`products.db`) is git-ignored, so product data stays out of the repository. In the i* SD model the Payment Service depends on the Customer directly for *Payment details*, so card data does not need to pass through the platform.

**Evaluation.** Camunda stores form data as process variables, and these are visible in Camunda Operate to anyone with access. To follow data minimisation, process variables should carry only a producer ID; a real notification service should look up contact details when it needs them instead of passing them through the process. Access to Operate should be limited to the people who need it, and finished process data should not be kept longer than needed. None of this is covered in our models or documentation yet.

---

## Ethical

### 5. Fairness to producers

**Issue.** The marketplace depends on local producers, many of them small businesses. The SR model shows *Calculate 5% commission* helping *Marketplace revenue* but hurting *Fair treatment of producers*, and producers depend on the platform for *Transparent commission* and *Fair incident handling*. The UK version of the Platform to Business Regulation applies to online intermediation services, including e-commerce marketplaces. It sets out what their terms and conditions must include and requires a statement of reasons when a business user's service is restricted, suspended or terminated (Pinsent Masons, 2023). We have not checked in detail whether BRFN falls in scope, but the principle is a fair one to design for.

**In our processes.** When validation fails, the producer gets a correction task named after the problem, for example *Correct price or quantity* (R4). The task reopens the product form with the earlier answers. For missing fields and food information, Worker A records the reason (`missingFields`, `foodInformationErrors`), but the product form does not show it. Of the correction tasks, only *Correct certification information* starts with a short explanation that the certificate could not be verified. When a product becomes unavailable, *Notify producer* tells them (R7), and *Notify producer of publication* confirms when a listing goes live (R5).

**Evaluation.** Producers are never rejected without a next step, which supports fairness. Two points work against it. First, for the product checks the producer sees only the task name. Worker A already records the reason for missing fields and food information, so showing it in the product form, as `forms/product-listing.form` (used with the strategic BPMN) does with `validationMessage`, would explain each correction. Second, when stock returns and the product is in season, Functionality B re-activates it automatically (R11). The SR model records this trade-off: *Wait for producer confirmation* helps *Accurate availability for customers* but hurts *Fast return to sale*, and we chose *Re-activate automatically if in season* for speed. The risk is that a product goes back on sale after a stock entry mistake. Notifying the producer on re-activation as well, not only when the product is hidden, would reduce that risk at little cost.

### 6. Human control over automation

**Issue.** Automated processes should not trap users or decide for them when the system itself has failed.

**In our processes.** If the certification service does not reply, Functionality A tries at most three times (`retryCount < 3`) and then gives the decision to the producer through the *Choose how to proceed* form (R9): keep the listing pending, or publish it without the organic claim. The form first tells the producer that the certificate could not be verified after 3 attempts.

**Evaluation.** The design does not wait forever and does not make the decision on the producer's behalf. This follows directly from the *Hold listing until service is back* alternative in the SR model. A gap found in our review has been fixed: *Record verification timeout* now starts the counter at 1 when it has no value (`if retryCount = null then 1 else retryCount + 1`), so the first timeout leads to a retry instead of a Camunda incident. The 10-second timer suits testing; a real certification service would need a longer wait.

---

## Social

### 7. Digital inclusion and community impact

**Issue.** Producers' technical skills vary a lot (Sprint 1 meeting notes), and the customer segments from the case study include schools, care homes and voluntary groups, where wrong allergen or availability information can affect vulnerable people.

**In our processes.** The forms mark required fields, field descriptions explain what to enter (for example, "None" if a product has no known allergens), the certificate number field only appears when the product is marked organic, and each correction task is named after the problem. Strict validation of food information and availability (issues 1 and 3) protects the customers most affected by errors.

**Evaluation.** This supports the Producer's *Low admin burden* quality in the i* model. Two limits: a correction task reopens the whole product form rather than only the field that failed, and we have not tested the forms for accessibility (for example, with a screen reader or keyboard only). Both would be sensible steps before Task 2.

---

## Professional

### 8. Professional practice

**Issue.** The BCS Code of Conduct asks members to have "due regard for public health, privacy, security and wellbeing of others", to "NOT claim any level of competence that you do not possess", and to "accept professional responsibility for your work" (BCS, no date).

**In our project:**
- **Public health and privacy:** issues 1 and 4 apply this directly.
- **Honest claims:** the certification service is simulated in Task 1 (issue 2), so in the demo it should be presented as a simulation, not as a working link to a control body.
- **Security:** the job workers handle Camunda credentials correctly: they read them from a `.env` file that is git-ignored, and only `.env.example` with placeholder values is committed. The repository itself is still public. The Sprint 1 actions refer to "the private repo", so it should be made private, with access for the module team.
- **Responsibility and transparency:** individual commits record who did what. The forms README, the test cases, Worker B's code, the traceability table, the stakeholder analysis and this document each include an "AI use" note; any other AI-assisted work should be disclosed in the same way.

---

## References

BCS, The Chartered Institute for IT (no date) *BCS Code of Conduct*. Available at: https://www.bcs.org/membership-and-registrations/become-a-member/bcs-code-of-conduct/ (Accessed: 30 November 2026).

Competition and Markets Authority (2025) *CMA to boost consumer and business confidence as new consumer protection regime comes into force*. Available at: https://www.gov.uk/government/news/cma-to-boost-consumer-and-business-confidence-as-new-consumer-protection-regime-comes-into-force (Accessed: 30 November 2026).

Department for Environment, Food & Rural Affairs (2025) *Organic food: labelling and advertising rules*. Available at: https://www.gov.uk/guidance/organic-food-labelling-rules (Accessed: 30 November 2026).

Food Standards Agency (2026) *Allergen guidance for food businesses*. Available at: https://www.gov.uk/government/publications/allergen-guidance-for-food-businesses/allergen-guidance-for-food-businesses (Accessed: 30 November 2026).

Information Commissioner's Office (no date) *Principle (c): Data minimisation*. Available at: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/a-guide-to-the-data-protection-principles/data-minimisation/ (Accessed: 30 November 2026).

Pinsent Masons (2023) *How the UK's Platform to Business Regulation impacts e-commerce*. Available at: https://www.pinsentmasons.com/out-law/guides/uk-platform-to-business-regulation-e-commerce (Accessed: 30 November 2026).

Regulation (EU) No 1169/2011 of the European Parliament and of the Council of 25 October 2011 on the provision of food information to consumers, Article 14. Available at: https://www.legislation.gov.uk/eur/2011/1169/article/14 (Accessed: 30 November 2026).

---

AI use: Claude helped me find sources and draft the first version of this evaluation. I then checked it against the sources, our process models and the i* models.
