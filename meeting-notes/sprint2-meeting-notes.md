# Sprint 2 Meeting Notes

| | |
|---|---|
| Project | Bristol Regional Food Network – Digital Marketplace |
| Module | UFCFTR-30-3 Distributed and Enterprise Software Development, Task 1 |
| Group | 32 |
| Sprint | Sprint 2 – Socio-Technical and Operational Modelling with Initial Automation (from 2 November 2026) |
| Planning meeting | 03/11/2026 |
| Present | All five members |
| Absent | None |
| Notes by | Ogan Bertun Alpaydin |

Written up from the planning meeting, the group chat and the repository history.

## Agenda

1. Actions from Sprint 1
2. What Sprint 2 needs
3. Who does what
4. Forms, user tasks and process data
5. Getting the diagrams into Camunda

## 1. Actions from Sprint 1

- The two functionalities (A: Product Listing and Validation, B: Inventory and Seasonal Availability) stay as agreed in Sprint 1.
- Sprint 1 work is on GitHub, each member committing from their own account.

## 2. What Sprint 2 needs

From the brief: completed i* SD and SR models, two detailed operational BPMN models, traceability between i*, strategic BPMN and operational BPMN, initial executable Camunda processes, Camunda user tasks and Forms, initial service tasks, and process variables, gateways and business logic.

## 3. Sprint 2 owners

| Member | Deliverable | Status | Evidence |
|---|---|---|---|
| Cem Basogul | i* Strategic Dependency and Strategic Rationale models | Done | `models/istar/` |
| Ei Thant | Strategic BPMN (enterprise level) and model traceability review | Done | `New BPMN diagram (3).bpmn`, `Sprint2_Model_Traceability_Ei.docx` |
| Aye Thiri Mon | Operational BPMN A – Product Listing and Validation and its three forms | Done | `Product Listing Operational BPMN/` |
| Arda Pekar | Operational BPMN B – Inventory and Seasonal Availability, its Camunda configuration and first test runs; deployment environment for the workspace | Done | `inventory-seasonal-availability-final.bpmn`, `evidence/` |
| Ogan Bertun Alpaydin | Camunda Forms and producer user tasks (including the user tasks and validation loop in the first Functionality A diagram), project board, meeting notes | Done | `forms/`, `New BPMN diagram (1).bpmn`, project board |

## 4. Forms, user tasks and process data

- Each producer user task gets a Camunda Form. The form field keys become the process variables that the gateways and service tasks read.
- A correction task reuses the same form, so the producer sees their earlier answers and only fixes what failed.
- The forms block obviously wrong input before it reaches the process: required fields, price at least 0.01, quantity at least 0.
- All producer user tasks are assigned to the `producers` candidate group.
- Functionality B uses `availableFrom` and `availableUntil` for the season dates.

## 5. Getting the diagrams into Camunda

- Both operational diagrams are made executable in Camunda Web Modeler, on the UWE Frenchay 2026 cluster. Arda set up the deployment environment for the workspace so everyone can deploy and test.
- Service tasks get job types so that workers can be added in Sprint 3.
- External Service is a separate pool, so its links are message flows.

## 6. Decisions

| Decision | Status |
|---|---|
| Sprint 2 owners as in section 3 | Agreed |
| One Camunda Form per producer user task; correction tasks reuse the same form | Agreed |
| Producer user tasks assigned to the `producers` candidate group | Agreed |
| B season dates named `availableFrom` / `availableUntil` | Agreed |
| Python job workers for the service tasks are Sprint 3 work | Agreed |
| Aye's operational diagram becomes the final Functionality A diagram; Bertun's first product listing form stays with the first version | Agreed (group chat) |
| Bertun links the forms to the user tasks in Camunda from now on, so the forms and diagrams stay in step | Agreed (group chat) |

## 7. Progress during the sprint

Dates are from the repository history.

| Date | What happened | Who |
|---|---|---|
| 02/11/2026 | Product listing and stock update forms added. First operational BPMN for Functionality B added. | Bertun, Arda |
| 03/11/2026 | i* SD and SR models added. | Cem |
| 10/11/2026 | Functionality B BPMN made more detailed. | Arda |
| 13/11/2026 | i* OR-refinement fixed (two goals renamed to "handled"). | Cem |
| 16/11/2026 | User tasks with forms and a data validation loop added to the first Functionality A diagram, and the project board linked in the README. Functionality B configured for Camunda, its process logic fixed and its final version added. | Bertun, Arda |
| 17/11/2026 | Operational BPMN A, its three forms and its Camunda configuration added. Strategic BPMN added. | Aye, Ei |
| 17–18/11/2026 | Aye's three forms added to `forms/`, duplicate files removed and the forms README updated with the linked user tasks. Functionality B test screenshots added. | Bertun, Arda |
| 19/11/2026 | Sprint 2 model traceability review added and the README updated. | Ei |

## 8. Actions

| Action | Owner | Due | Status |
|---|---|---|---|
| Upload the forms to `forms/` and link them to the producer user tasks | Bertun | Before Sprint 2 review | Done |
| Commit the i* models | Cem | Before Sprint 2 review | Done |
| Commit the strategic BPMN and the traceability review | Ei | Before Sprint 2 review | Done |
| Commit the operational BPMN A and its forms | Aye | Before Sprint 2 review | Done |
| Commit the operational BPMN B with its Camunda configuration | Arda | Before Sprint 2 review | Done |
| Prepare own part of the Sprint 2 presentation | Everyone | Sprint 2 review | Done |

## Next meeting

* **Date:** Sprint 3 planning, at the start of Sprint 3 (from 23/11/2026)
* **Agenda:** Sprint 2 feedback, Python job workers, integration between A and B, testing, LESP, Sprint 3 owners

## AI use

These notes were written up with help from Claude (Anthropic) from the group chat and the repository history. I checked them against both before uploading.
