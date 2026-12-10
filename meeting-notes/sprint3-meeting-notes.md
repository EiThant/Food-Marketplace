# Sprint 3 Meeting Notes

| | |
|---|---|
| Project | Bristol Regional Food Network – Digital Marketplace |
| Module | UFCFTR-30-3 Distributed and Enterprise Software Development, Task 1 |
| Group | 32 |
| Sprint | Sprint 3 – Final Implementation, Integration and In-Class Demonstration (from 23 November 2026) |
| Planning meeting | At the start of Sprint 3 (from 23/11/2026) |
| Present | All five members |
| Absent | None |
| Notes by | Ogan Bertun Alpaydin |

Written up from the planning meeting, the group chat and the repository history.

## Agenda

1. Sprint 2 outcome
2. What Sprint 3 needs
3. Who does what
4. Workers, integration and testing
5. Contribution Matrix and submission

## 1. Sprint 2 outcome

- i* models, strategic BPMN, both operational BPMN models, forms and the traceability review are on GitHub.
- Both diagrams run in Camunda, but the service tasks still have to be completed by hand. Sprint 3 adds the workers.

## 2. What Sprint 3 needs

From the brief: end-to-end execution of both processes in Camunda, Forms and user interaction, service tasks and automated logic, integration between the components, process variables and data flow, alternative and exception flows, consistency between the models and the implementation, readiness for Task 2, LESP, and a complete and auditable repository.

## 3. Sprint 3 owners

Aye posted the Sprint 3 plan in the group chat and everyone added and checked their own tasks.

| Member | Deliverable | Status | Evidence |
|---|---|---|---|
| Aye Thiri Mon | Python job workers for Functionality A (all service tasks, certification workflow), A–B integration test | Done | `worker-a/`, `integration-tests/` |
| Arda Pekar | Python job workers for Functionality B, shared SQLite product module | Done | `workers/functionality_b/` |
| Ei Thant | Integration service and tests between A and B | Done | `integration/` |
| Cem Basogul | Traceability from i* to Camunda, LESP evaluation, stakeholder analysis updates | Done | `docs/traceability.md`, `docs/lesp.md` |
| Ogan Bertun Alpaydin | Form updates, group-level end-to-end test cases and test runs, project board, meeting notes, Contribution Matrix | Done (matrix being signed) | `test-cases.md`, `evidence/sprint3-tests/`, `forms/` |

## 4. Workers, integration and testing

- The workers are written in Python and connect to the UWE Frenchay 2026 cluster. Credentials stay in a local `.env` file and are never committed (`.env.example` shows the format).
- A and B share one SQLite product database and are linked by `productId`.
- Job types must not clash between A and B. A uses the `brfn-group32-` prefix and Worker B uses `notify-producer-b`.
- Bertun writes the group-level end-to-end test cases and runs them through the forms, using Aye's and Arda's workers when they are ready.
- Test results, findings and screenshots go in `test-cases.md`.

## 5. Decisions

| Decision | Status |
|---|---|
| Sprint 3 owners as in section 3 | Agreed |
| Python job workers, credentials only in `.env` | Agreed |
| Shared SQLite database, A and B linked by `productId` | Agreed |
| Unique job types for A and B | Agreed |
| One group test document with results and evidence (`test-cases.md`) | Agreed |

## 6. Progress and decisions during the sprint

Dates are from the repository history and the group chat.

| Date | What happened | Who |
|---|---|---|
| 29–30/11/2026 | Sprint 3 traceability from i* to Camunda, LESP evaluation and stakeholder analysis update added. | Cem |
| 30/11/2026 | Review of the BPMN files against the forms found seven points (R1–R7). The certificate number key was made the same in both certification forms and explanation texts were added. | Bertun |
| 01/12/2026 | First version of the test cases uploaded. Worker B and the shared SQLite module added. Worker A product validation and non-organic publication added. Test column in the traceability filled from the test cases. | Bertun, Arda, Aye, Cem |
| 02/12/2026 | Worker A certification, timeout and fallback workflows completed. A product published in A was ordered in B with the same `productId` (integration run). | Aye |
| 06/12/2026 | Integration service and tests merged. Traceability and LESP updated. Seven Functionality A tests passed in Camunda Test mode. | Ei, Cem, Bertun |
| 06/12/2026 | Bertun's account cannot start instances on the cluster, so the tests run in Camunda Test mode with the service tasks completed by hand. | Bertun |
| 07/12/2026 | Outdated duplicate of the operational A diagram removed. | Aye |
| 08/12/2026 | The certification tests (A06, A07) cannot be finished by hand because the 10-second timeout fires first, so they were run with Aye's workers (A07 on 02/12, A06 on 08/12). All five Functionality B tests passed. All 14 test cases passed. | Bertun, Aye |
| 09/12/2026 | Contribution Matrix draft shared and corrected. The template rows were changed to fit the Camunda work (the template is written for Django). Everyone agreed on 20% overall contribution each. Test results, screenshots and the forms README uploaded. Strategic BPMN updated. Traceability open points updated. | Group, Bertun, Ei, Cem |

## 7. Findings from testing

Full details are in [`test-cases.md`](../test-cases.md).

| # | Finding | Status | Owner |
|---|---|---|---|
| R1 | Message correlation on `productId` before it exists | Resolved: correlates on `verificationRequestId` | Aye |
| R2 | `retryCount` not set before the first timeout | Resolved: script handles null | Aye |
| R3 | Different certificate number keys in two forms | Resolved | Bertun |
| R4 | B BPMN still uses `notify-producer`, Worker B listens on `notify-producer-b` | Open | Arda |
| R5 | Different date keys in A and B | Open | Aye, Arda |
| R6 | Which checks the forms do and which the workers do | Resolved | Bertun |
| R7 | 10-second verification timeout is too short for real use | Open | Aye |
| R8 | No default flow on the gateways | Open | Aye, Arda |
| R9 | Process name of A is still "New BPMN diagram" | Open | Aye |
| R10 | B BPMN in the repository is older than the deployed one | Open | Arda |

## 8. Actions before submission

| Action | Owner | Due | Status |
|---|---|---|---|
| Sign the Contribution Matrix and upload it as a PDF | Everyone, Bertun | 10/12/2026, before 14:00 | In progress |
| Add a setup README to `worker-a/` and fill in the empty README in `Product Listing Operational BPMN/` | Aye | 10/12/2026, before 14:00 | Done |
| Export the current B diagram from Camunda (R4, R10) and remove the old `inventory-seasonal-availability.bpmn` | Arda | 10/12/2026, before 14:00 | Open |
| Rename `Strategic_BPMN_Updated.bpmn.bpmn` | Ei | 10/12/2026, before 14:00 | Open |
| Prepare own part of the final demo and the Q&A | Everyone | Final demo (week of 14/12/2026) | Open |

## Key dates

| | |
|---|---|
| Final demonstration | Week of 14/12/2026, in class |
| Final repository submission | 10 December 2026, before 14:00, no late window |

## AI use

These notes were written up with help from Claude (Anthropic) from the group chat and the repository history. I checked them against both before uploading.
