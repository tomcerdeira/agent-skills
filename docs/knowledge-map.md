# Knowledge map

A summary of what the evidence shows, with private detail removed. The full reports stay in the local research folder.

## Where the owner's experience is

| Area | Years | Depth |
|---|---|---|
| TypeScript backend APIs | 2022 to 2026 | Deep. Most review comments are here. |
| Data ingestion and scraping pipelines | 2022 to 2026 | Deep. Rate limits, retries, long-running jobs. |
| SQL and document databases | 2022 to 2026 | Solid. Migrations, constraints, upserts, large tables. |
| React and Next.js frontends | 2023 to 2026 | Solid. Search and list UIs, URL state, design-system rules. |
| CI, deploy and serverless platforms | 2023 to 2026 | Solid. Several platform moves, strong focus on CI and run cost. |
| Observability | 2024 to 2026 | Working. Request ids, traces, log-based checks after deploys. |
| LLM features and agents | 2024 to 2026 | Solid. Agent tools, evals on real runs, cost per turn. |
| Working with coding agents | 2025 to 2026 | Deep. Briefs, parallel agents, review loops, skills, hooks. |

## The eight clusters and where each went

| Cluster | Units | Main lessons | Lives in |
|---|---|---|---|
| Agents and communication | about 330 | Act inside the mode the owner set; do every step yourself; short reports with a decision | `principles/core.md`, `delegation-briefs`, `spec-before-build` |
| Git and scope | about 300 | Never commit, push or merge past the words given; change only what was named | `principles/core.md`, `ship-readiness`, guard hook (force push, hook skipping, author override; merge and publish as an opt-in rule) |
| Verification and debugging | about 330 | Prove the real flow; prove the environment runs your code; stop after two failed fixes | `root-cause-debugging`, `prove-it-works` |
| Code and architecture | about 280 | Reuse before writing; no early abstraction; refactors keep behavior | `behavior-preserving-refactor`, `principles/core.md` |
| Data | about 220 | Dry run, limit, sample, then all; know every reader before a drop | `safe-data-change`, `schema-and-query-review` |
| Frontend | about 300 | Calm UI, existing components, state in the URL, no loading flash | `ui-build-rules` |
| Infrastructure, cost and security | about 220 | Measure cost from real meters; cap paid runs; no secrets in output | `cost-reduction-pass`, `principles/core.md`, guard hook |
| LLM features | about 120 | The model judges, code does the rest; compare old and new on real inputs | `llm-change-eval` |

Unit counts are approximate. Some units sit in two clusters.

## The most repeated corrections

1. The agent said "done" without running the real flow.
2. The agent committed, pushed or merged without being asked.
3. The agent asked the owner to run a step the agent could run itself.
4. The agent tried a third variant of a fix that had failed twice.
5. The agent added things nobody asked for: flags, fallbacks, caches, comments, docs.
6. The agent tested against an old deployment or the wrong backend.
7. The agent built a new component or helper when one existed.
8. The agent gave a long report with no answer at the top.

## What changed over time

- Until about 2025-09 the owner pasted logs and repros by hand. Now the agent must fetch them.
- "Tell me what to run" (early 2026) became "do it yourself and show proof".
- Plans kept in repo docs (early 2026) became plans that are deleted when the work ships.
- Feature flags and side-by-side copies (early 2026) became change in place.
- Test-first with a coverage target (older rule file) is in question. Recent work deletes low-value tests. See the open questions in `principles/core.md`.

## What was left out

- Runbooks for one company's deploy, preview and data systems.
- Vendor-specific facts that go stale.
- Anything seen once.
- Habits the owner later reversed.
