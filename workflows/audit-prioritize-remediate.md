# Audit, prioritize, remediate

For a pass over something that already exists: dead code, duplicated code, test bloat, slow queries, a cloud or vendor bill, CI minutes.

**Inputs.** The goal in one sentence with its measure (lines, dollars per month, minutes, p95), and the scope (which repos, services, accounts).

| Stage | Skill | Output handed on | Owner decides |
|---|---|---|---|
| 1. Audit, read-only | `spec-before-build` for the exploration report; `cost-reduction-pass` for money; `schema-and-query-review` for databases | Findings saved as a markdown file, each with evidence and a measured size | |
| 2. Rank | The same skill | One list ordered by payoff against the stated goal, split into easy, medium, large, with risk per item | Which items to do, and in what order |
| 3. Remediate | `behavior-preserving-refactor`, `safe-data-change`, or `cost-reduction-pass`, by item type | One change per item or per coherent group, each provably safe | |
| 4. Validate | `prove-it-works`; for cost, compare the bill or meter before and after | Measured result per item against the goal | |
| 5. Ship | `ship-readiness` | Merged changes with a risk report each | Go to merge |

**Parallel.** Stage 1 splits well by area, one read-only sub-agent each. In stage 3, the easy tier can run as parallel sub-agents on separate branches while the orchestrator reviews every diff (`delegation-briefs`).

**Decision points.** After stage 2, drop items that do not serve the stated goal, even if they are real problems. Before any delete of data or infrastructure, show the proof that nothing uses it.

**Done when** each chosen item has a measured before and after, and the remaining items are listed with a reason for leaving them.
