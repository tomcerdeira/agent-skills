---
name: explore-report
description: Read-only investigation that ends in a ranked findings report, always persisted as a folder of .md docs written for a future implementation agent. Use when the user says "do not implement, just explore", asks for findings or your take or an audit, or wants an investigation another agent will act on later. Never edits code.
---

# Explore report

Investigation only. The deliverable is a report plus a persisted doc folder. Never code changes.

## Hard read-only contract

- No code edits, no branch switches, no git writes. Database and store access is read-only and declared as such in every doc header.
- The only writes allowed are the report artifacts under `/tmp/`.
- Default scope: the current branch, worktree, or PR. Arguments may name another branch, PR, or worktree. Investigate there without disturbing it.

## Investigation

1. Read prior docs on the topic first. Check `/tmp/`, project memory, notes. Known findings from earlier rounds are residues. Do NOT re-report them as new.
1b. Respect scale realities before querying. Check collection and index sizes and use indexed, bounded reads. Unbounded aggregations on large stores have hung sessions repeatedly. The same mistake recurred across fresh sessions because it wasn't written down. If a store is too big to scan, say so and sample instead.
2. When the scope spans multiple repos or data stores, fan out read-only subagents: one per repo plus one cross-repo seam pass, each with a self-contained prompt ending "read-only, report file:line findings, do not edit". If your environment can't spawn subagents, sweep the areas sequentially yourself. In T3 Code, `delegate_task` can send one sweep to another provider's model. Two models that read the same code alone disagree where the evidence is thin, and those spots are the ones to re-verify first.
3. **Independently re-verify every subagent finding in the code before including it.** Aggregation without verification is not a report.

## Report contract

Deliver in chat AND persist. See below. Structure:

- **TL;DR verdict.** Bolded one-liner plus verdict table when there are multiple subjects.
- **Ranked findings**, most severe first, grouped per repo or PR. Severity taxonomy: `blocker / should-fix / nit`. Use Tier 0 to 3 for cleanup or audit-style rounds. Each finding:
  - one-line title with severity
  - **Evidence.** Exact counts, ids, `path/file.ts:line`. History claims carry `SHA` + PR# + date + author
  - **Root-cause chain.** Numbered steps, each anchored to code or data
  - **Fix.** Tagged by category and effort, e.g. `[data, fastest visible win]`, `[code, ship-gate]`, `[process]`, `[product call needed]`. State a recommendation when options exist
- **Confirmed clean.** The big things verified true. Negative results are reported explicitly.
- **Suggested order of operations.** Safety and cheap-high-value first, investigate-before-touching last.
- **Caveats.** Scan-scope limits, anything that must be re-verified before acting.
- Close the chat report with one paragraph plus ordered bullets of what should be done and in what order.

## Persistence. Always

Always create a topic folder: `/tmp/<topic-slug>/` with numbered .md docs.

- `00-OVERVIEW.md`: purpose blockquote addressed to a future agent, "so a future agent can plan or execute X", the one-paragraph mental model with the key invariant as a blockquote, per-repo role table if multi-repo, and a doc index, "Document set, read in this order", with one-line purposes, ending "Act on this." pointing at the decision doc.
- `NN-<slice>.md` docs in reading order. Use decade numbering, 00, 10, 20, and so on, as namespacing for large audits. Incidents may instead be an evidence doc plus a decisions doc that cross-reference each other.
- **Every doc header pins:** date, status such as "diagnosis complete, nothing implemented", verified-against branch@SHA / PR#, the read-only declaration, companion-doc links.
- Style: written for AI agents, not humans. Dense, factual, path-anchored, no narrative padding. A doc is a map, not a copy. Link file paths instead of restating what's derivable from code. Diagrams are ASCII box-and-arrow. Mermaid only if the user asks.

## Lifecycle after the report

- Docs are living state. When execution starts, prepend dated execution-status blocks and mark findings with strikethrough + DONE + commit SHAs. Keep the original finding text intact.
- When the user wants to hand execution to a long-running agent, produce a goal paragraph referencing the folder by absolute path. Under 4,000 characters. Validate the length before returning it. It must contain: the docs reference, target branch or PR, do-not-touch constraints, definition of done with per-item reporting, and verification requirements.
- If the round graduates into phased execution, grow the folder with `briefs/` for per-phase self-contained specs and `checkpoints/` for post-phase notes: what changed, how to test, ambiguities resolved.
