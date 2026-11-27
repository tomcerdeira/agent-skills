# How this repo was built

This file describes the method. The raw material and the detailed reports stay in a local research folder that is not part of this repo.

## Sources

| Source | Period | Use |
|---|---|---|
| Agent session logs from four harnesses | 2024-08 to 2026-11 | Main source. Only messages the owner typed. |
| Global agent rules, memory notes, hooks and installed skills | 2026 | What the owner chose to make permanent |
| Git history and the owner's review comments on pull requests | 2020 to 2026 | What the owner asked other people to change |
| Public documentation of the harnesses and the Agent Skills format | 2026-11 | File locations, formats, hook contracts |

Not available: chat exports from web chat products, ticket and wiki tools, and agent sessions from one harness before 2026-07.

## Steps

1. Inventory every source with dates, volume, ownership and access.
2. Extract the owner's own messages. Agent text, tool output and sub-agent transcripts are left out.
3. Read the messages in batches. Each finding becomes a knowledge unit: the lesson, the situation, the reason, when it applies, a date, a confidence and an evidence class.
4. Group the units into eight topic clusters and write one synthesis per cluster: principles, decision procedures, negative knowledge, changes over time, conflicts.
5. Hold out four batches of units. They never reached the authors and are used only for the evals.
6. Write each asset from the synthesis, with no access to other skills on the machine.
7. Validate, evaluate, and have an agent that wrote nothing review the whole repo.

## Evidence classes

| Class | Meaning | Share of 2,102 units |
|---|---|---|
| 1 | The owner said it explicitly | 47% |
| 2 | The owner did or asked for it repeatedly | 27% |
| 3 | The owner accepted an implementation with a reason | 12% |
| 4 | Inferred from behavior | 6% |
| 5 | Tied to one context | 3% |
| 6 | Agent suggestion nobody confirmed | 2% |
| 7 | Rejected or later replaced | 2% |

Rules in this repo rest on classes 1 and 2. Class 7 units became "do not" rules or notes on what changed. Class 6 units were not used.

## What kept material out

- It restates what a capable agent does anyway.
- It only makes sense on one company's or one project's systems.
- It appeared once.
- The owner later reversed it.
- Its origin or ownership was unclear.

## Known weak points

- Most evidence is from late 2025 and 2026. The repo describes how the owner works now.
- Session logs show corrections. They under-report what went well without comment.
- Counts in `docs/principles-evidence.md` are approximate, because batches overlap.
- Much of the source work was done for employers and clients. Only general lessons were kept, written fresh. Before each publish, the validator runs with a private term list (`scripts/validate --denylist FILE`) that lives outside the repo.
