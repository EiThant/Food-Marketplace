# Stakeholder Analysis (Sprint 3 update)

Group 32 · Bristol Regional Food Network · Use Case 1: Producer Product Listing and Inventory Management

Owner: Cem Basogul

This updates the Sprint 1 [Stakeholder Analysis](../Stakeholder%20Analysis.docx). The Sprint 1 version listed three stakeholders. At the Sprint 1 meeting the group agreed on five, and the i* models built in Sprint 2 add three more actors. This version brings all three sources into line.

---

## 1. Stakeholders

| Stakeholder | i* actor (type) | Role in Use Case 1 | Main interests | BPMN lane / pool |
|---|---|---|---|---|
| **Producer** | Producer (Actor) | Adds products, updates stock and sets seasonal availability. Technical skills vary, so tasks must be quick and simple. | Products published quickly; low admin burden; fair and transparent commission; fair handling of quality incidents | Producer lane in A and B |
| **Customer** | Customer (Actor) | Sees published products and whether they are available. Segments from the case study: young professionals and families, community groups (schools, care homes, voluntary groups), independent restaurants and cafés. | Accurate availability; accurate allergen information; trustworthy organic claims; personal data protected | Customer pool in B (receives availability updates) |
| **Marketplace Platform** | Marketplace Platform (Agent) | The software. Validates product details, requests certification checks, publishes valid listings and keeps availability up to date. | Trustworthy listings; accurate availability; listings that keep working when an external service is down | Marketplace Platform lane in A and B |
| **Certification Verification Service** | Certification Verification Service (Agent) | External or simulated service that checks organic claims. It may not always be available. | Complete certification details from the platform | External Certification Service pool in A |
| **Marketplace Administrator** | Marketplace Administrator (Role) | Looks after marketplace operations and food safety. A role played by someone in BRFN. | Traceable records; incidents reviewed and resolved | Not in A or B (Use Case 3) |

## 2. Influence and interest

| Stakeholder | Influence | Interest in Use Case 1 | Approach |
|---|---|---|---|
| Producer | High: without producers there are no listings | High: Use Case 1 is their workflow | Involve closely; keep forms short and clear |
| Customer | Medium: decides whether to buy, but has no direct role in listing | High: depends on accurate listings | Keep informed through accurate product and availability information |
| Marketplace Administrator | High: sets rules and handles food-safety issues | Medium: Use Case 1 affects data quality they rely on | Keep satisfied; make records traceable |
| Certification Verification Service | Medium: can block an organic claim | Low: only involved when organic is claimed | Monitor; design for outages (timeout and retry path) |
| Marketplace Platform | System, not a decision-maker | – | Implements the rules above |

## 3. Additional actors in the i* models

The i* models describe the whole marketplace (Use Cases 1–3), so they include three actors beyond the five stakeholders above:

- **BRFN (Marketplace Operator), Actor:** the business that runs the marketplace and takes the 5% commission. Kept separate from the Marketplace Platform (the software) to show the socio-technical split. The Administrator role participates in BRFN.
- **Payment Service, Agent:** handles customer payments in Use Case 2. Payment details go directly from the Customer to this service, so card data does not need to pass through the platform.
- **Notification Service, Agent:** sends food-safety alerts to customers in Use Case 3.

These three are outside our two functionalities, so they do not appear in the operational BPMN. The only other part of the marketplace shown there is the Order Management pool (Use Case 2), which sends order confirmations to Functionality B.

## 4. Links to other artefacts

- i* models: `models/istar/` (SD shows each stakeholder's dependencies; SR shows the Producer's and the Platform's goals)
- Traceability: `docs/traceability.md`
- Sprint 1 meeting notes: `meeting-notes/sprint1-meeting-notes.md` (section 2, agreed stakeholders)

---

AI use: Claude helped me draft the first version of this update. I then checked it against the Sprint 1 analysis, the meeting notes and the i* models.
