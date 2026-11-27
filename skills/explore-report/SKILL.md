---
name: explore-report
description: Read-only investigation that ends in a ranked findings report, always persisted as a folder of .md docs written for a future implementation agent, plus one clean HTML page of the findings for the owner, with a plain-words TL;DR at the top and diagrams where they help. On request it also writes and reviews a plan that a fresh agent can run with no chat context. Use when the user says "do not implement, just explore", "is it viable", "spec it out", "plan this" or "check the plan again", asks for findings or your take or an audit, or wants an investigation or plan another agent will act on later. Never edits code.
---

# Explore report

Investigation only. The deliverable is a report, a persisted doc folder and one HTML page. Never code changes.

## Hard read-only contract

- No code edits, no branch switches, no git writes. Database and store access is read-only and declared as such in every doc header.
- The only writes allowed are the report artifacts under `/tmp/`.
- Default scope: the current branch, worktree, or PR. Arguments may name another branch, PR, or worktree. Investigate there without disturbing it.

## Read the mode first

The user's latest message sets the mode. A later message overrides an earlier one.

| User's words | Mode | Where you stop |
|---|---|---|
| "explore", "diagnose first", "just list it", "what's your take", "is it viable", "don't implement yet" | Explore | Findings report, then wait |
| "spec it out", "plan first", "plan this for later", "if viable, spec it" | Plan | Report, then a reviewed plan file, then wait for go |
| "implement", "do it", "go", a one-letter answer to your options | Implement | This skill ends. Run the plan to the end without asking |

Two mistakes pull in opposite directions: editing when the user asked only to explore, and stopping at a plan after the user said go. If the user says "think first" after you began editing, revert what you changed for that request. Skip this skill for a one-line or single-file fix.

## Investigation

0. Get the raw request. Fetch the real ticket text and its thread, or copy the user's message word for word. Then restate the core need in one or two sentences. A plan made from a paraphrase gets thrown out.
0b. Read the system on the default branch, not on a feature branch that may be many commits behind.

1. Read prior docs on the topic first. Check `/tmp/`, project memory, notes. Known findings from earlier rounds are residues. Do NOT re-report them as new.
1b. Respect scale realities before querying. Check collection and index sizes and use indexed, bounded reads. Unbounded aggregations on large stores have hung sessions repeatedly. The same mistake recurred across fresh sessions because it wasn't written down. If a store is too big to scan, say so and sample instead.
2. When the scope spans multiple repos or data stores, fan out read-only subagents: one per repo plus one cross-repo seam pass, each with a self-contained prompt ending "read-only, report file:line findings, do not edit". If your environment can't spawn subagents, sweep the areas sequentially yourself. In T3 Code, `delegate_task` can send one sweep to another provider's model. Two models that read the same code alone disagree where the evidence is thin, and those spots are the ones to re-verify first.
3. **Independently re-verify every subagent finding in the code before including it.** Aggregation without verification is not a report.
4. Find out why each part you might change or remove exists. Use `git log -S'<string>' -- <file>`, `git blame`, the PR and the ticket. If a PR from the last few days set the current behavior, name who and when, and flag it as a decision the user must confirm before it is reversed.
5. Search before you propose anything new. For each route, component, helper, table, job or event a fix would create, search by name, by synonyms and in sibling folders. Record the search terms. Propose a new piece only when the search comes back empty.
6. Inside a mode, ask nothing you can find yourself. Questions go in one batched list at the end.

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

## HTML report. Always

The .md docs are for agents. The HTML page is for the owner. Write it last, from the verified findings, to `/tmp/<topic-slug>/report.html`. Start from [assets/report-template.html](assets/report-template.html) and keep its styles.

- **TL;DR first.** Right under the title: 3 to 5 bullets a 15-year-old can follow. Short sentences and plain words. No file paths, ids, acronyms or severity words. Say what is wrong, why, and what to do first.
- **Same findings, same order** as the chat report. Each finding opens with one or two plain sentences, then evidence, cause and fix. Do not add a claim that is not in the .md docs.
- **Diagrams only where they help.** Draw one when a flow, a cause chain, a before and after, or how the parts connect is faster to see than to read. Use inline SVG with the template's classes, at most about 7 boxes, with a one-sentence caption. Mark the failing step with `hot`. No diagram for a single-file finding.
- **Look.** Light mode only. White page, grey text and lines, one column. Color only on severity words and the failing step. No icons, no shadows, no gradients, no boxes inside boxes.
- **One file.** All CSS inline. No scripts, no CDN, no web fonts, no external images. It must open from disk.
- Delete template sections that have no content. Link the .md docs at the bottom with relative paths.
- Give the absolute path of `report.html` in the chat report. If a tool to show HTML in the conversation exists, show it there too.
- When findings change later, update `report.html` in the same edit as the .md docs.

## Lifecycle after the report

- Docs are living state. When execution starts, prepend dated execution-status blocks and mark findings with strikethrough + DONE + commit SHAs. Keep the original finding text intact.
- When the user wants to hand execution to a long-running agent, produce a goal paragraph referencing the folder by absolute path. Under 4,000 characters. Validate the length before returning it. It must contain: the docs reference, target branch or PR, do-not-touch constraints, definition of done with per-item reporting, and verification requirements.
- If the round graduates into phased execution, grow the folder with `briefs/` for per-phase self-contained specs and `checkpoints/` for post-phase notes: what changed, how to test, ambiguities resolved.

## Plan mode: from findings to a plan

Do this only when the user asked for a plan or a spec. The plan file is the one extra write this mode allows.

1. Give a viability take in one paragraph: is it worth doing, the smallest version that meets the need, and the cost of doing nothing.
2. Write the plan from [assets/plan-template.md](assets/plan-template.md). Keep the template order. Fill every section or write "none". Use exact file paths. Paste the closing gates as written. For a docs-only task, state that no code may change and name the output file.
3. Choose the lightest option first: a process change or a built-in feature, then a one-off script, then a feature. Plan the smallest version and park the rest under non-goals.
4. One branch and one PR per repo is the default. Plan a second PR in the same repo only for a separate rollback or deploy order, and say why.
5. Do not add soak periods or calendar waits to phases. A wait needs evidence, such as a metric that must settle.
6. Batch the open questions at the end of the plan. Include only decisions that change the outcome and that code, docs or data cannot answer. Number them, give each two options with their cost, and mark your pick so the user can answer "1a 2b". Decide low-stakes details yourself and list them under "Decisions taken".
7. Review the plan file with [references/plan-review.md](references/plan-review.md). Run its passes in order, edit the file after each pass and log what changed. Run at least two passes. Stop after the first pass that finds nothing, or after three.
8. Hand back the TL;DR, the plan path, the numbered questions and your picks. Wait for go.

Rules for the plan file:

- Revise the plan in the file, never only in chat. Say which file changed.
- Delete notes about older versions of the plan. They confuse the agent that runs it.
- When the plan adds a convention, a shared helper or a new command, the same phase updates the repo's agent instruction file with the rule and a short example.
- Keep the plan where the executing agent will look while work runs. When the work ships, delete it or move its status to the PR thread.
- When the build later shows the plan was wrong, stop, fix the plan file, then continue.
- Unattended runs never ask. Take your pick on each question, record it under "Decisions taken", and still stop before build unless the brief authorized building.

