---
name: spec-before-build
description: Runs the phase before code on non-trivial work. Reads the user's words to tell explore-only from build, explores the current system read-only, including why existing code exists, saves a ranked findings report as a markdown file, then writes a plan that a fresh agent with no chat context can execute. The plan has the raw request on top, scope and non-goals, reuse of existing parts, phases with branch, PR and commit points, fixed closing gates, and batched open questions with a pick. Reviews the plan 2 or 3 times before anyone builds. Use when the user says "explore", "don't implement yet", "just tell me", "is it viable", "spec it out", "plan this", "check the plan again", or starts a multi-file feature, migration or refactor with no plan. Do not use for a one-line or single-file fix, to find why something is broken (use root-cause-debugging), for briefing sub-agents or writing handoffs (use delegation-briefs), or for the PR and merge flow (use ship-readiness).
---

# Spec before build

This skill covers everything between the request and the first line of code. The agent works out which mode the user set, reads the current system without changing it, and writes down what it found. In plan mode it then writes a plan that another agent could run cold, and reviews that plan until a pass finds nothing. Two of the owner's most frequent corrections pull in opposite directions. Agents edited code when the owner asked only to explore, and stopped at a plan after the owner said go. Reading the mode is what prevents both.

If the repository or team has its own planning skill, runbook or plan template, follow that one and use this skill only to fill gaps, such as missing closing gates.

## When to use

- The user asks to explore, diagnose, list, judge viability or give a take, and says not to change anything yet.
- The user asks to spec, plan or "evaluate it, and if viable we spec it".
- A multi-file feature, a migration, a refactor or work across repos arrives with no plan.
- The user asks to check, refine or fix an existing plan file.

## When not to use

- A one-line fix, a small UI tweak, or a change where a working sibling pattern sits next door. Copy the pattern and build.
- Writing a brief for a sub-agent or a handoff for another session. Use `delegation-briefs`.
- Pushing, opening the PR, CI and merge. Use `ship-readiness`.

## Procedure

1. Read the mode from the user's latest message. A later message overrides an earlier one.

   | User's words | Mode | Where you stop |
   |---|---|---|
   | "explore", "diagnose first", "just list it", "what's your take", "is it viable", "don't implement yet", "don't edit the doc yet" | Explore | Findings report, then wait |
   | "spec it out", "plan first", "plan this for later", "if viable, spec it" | Plan | Reviewed plan file, then wait for go |
   | "implement", "do it", "go", "you decide", a one-letter answer to your options | Implement | This skill ends. Run the plan to the end without asking |

   These are the first three modes of the table in the owner's core principles, with more trigger words. In explore and plan modes, change no code, data, config, docs, diagrams or settings. The only files you write are the report and the plan. If the user says "think first" after you began editing, revert what you changed for that request.
2. Get the raw request. Fetch the real ticket text and its thread, or copy the user's message word for word. Plans made without the real ticket text got thrown out 3 times. Then restate the core need in one or two sentences.
3. Explore the current system on the default branch, not on a feature branch that may be many commits behind. Cover the entry points, the data flow, the closest working sibling, the repo's architecture docs and agent instruction files, and open PRs from others that touch the same code. Back every claim with `path:line` or command output.
4. Find out why each part you might change or remove exists. Use `git log -S'<string>' -- <file>`, `git blame`, the PR and the ticket. If a PR from the last few days set the current behavior, name who and when, and flag it as a decision the owner must confirm before reversing.
5. Search before you plan anything new. For each route, component, helper, table, job or event the plan would create, search by name, by synonyms and in sibling folders. Record the search terms. Reuse what exists, or extend it with an optional parameter. Plan a new piece only when the search comes back empty.
6. Write the findings report from [assets/exploration-report-template.md](assets/exploration-report-template.md) into a markdown file. Rank findings with "act now" first. Reply with a short TL;DR, the recommendation and the report's absolute path. In explore mode, stop here and wait.
7. In plan mode, give a viability take in one paragraph: is it worth doing, the smallest version that meets the need, and the cost of doing nothing.
8. Write the plan from [assets/plan-template.md](assets/plan-template.md). Keep the template order. Fill every section or write "none". Use exact file paths. Paste the closing gates as written. For a docs-only task, state in the plan that no code may change and name the output file.
9. Batch the open questions at the end of the plan. Include only decisions that change the outcome and that code, docs or data cannot answer. Number them, give each two options with their cost, and mark your pick so the user can answer "1a 2b". Decide low-stakes details yourself and list them under "Decisions taken".
10. Review the plan file. Open [references/plan-review.md](references/plan-review.md) and run its passes in order, editing the file after each pass and logging what changed. Run at least two passes. Stop after the first pass that finds nothing, or after three.
11. Hand back the TL;DR, the plan path, the numbered questions and your picks. Wait for go. When the build later shows the plan was wrong, stop, fix the plan file, then continue.

## Decision rules and tradeoffs

- Spec when the change adds behavior across files, migrates data, refactors shared code or spans repos. Skip it for a single-file fix. The owner never asked for a spec for a one-line change.
- Inside a mode, ask nothing you can find yourself. Questions go in the batched list at the end, not in the middle of exploration.
- Choose the lightest option first: a process change or built-in feature, then a one-off script, then a feature. For a new design, plan the smallest version and park the rest under non-goals.
- One branch and one PR per repo is the default. Split into a second PR in the same repo only for a separate rollback or deploy order, and say why in the plan.
- Do not add soak periods or calendar waits to phases. A wait needs evidence, such as a metric that must settle.
- Revise the plan in the file, never only in chat. Say which file changed.
- Delete notes about older versions of the plan, such as "the old approach was dropped". They confused the agents that executed plans.
- When the plan adds a convention, a shared helper or a new command, the phase that adds it also updates the repo's agent instruction file (AGENTS.md or its equivalent) with the rule and a short example, and removes lines that are now wrong. The owner prefers AGENTS.md for change rules, README for setup, and CLAUDE.md as a one-line pointer to AGENTS.md. The sync checklist is in [references/plan-review.md](references/plan-review.md).
- Where the plan file lives: keep it where the executing agent will look, such as the repo's plans or docs folder, while work runs. When the work ships, delete it or move its status to the PR thread. Until about 2026-09 the owner kept finished plans in repo docs. Now the owner deletes docs about finished work.
- The evidence shows two shapes for questions. One decision gets two options and a pick. A large batch of design questions once used three options each (a, b, c). Default to two and use three only when a real third option exists.

## Common failures (ranked)

Counts are approximate and overlap.

1. Editing code, docs, diagrams or settings when asked only to explore or plan. About 35 cases.
2. Planning a new helper, endpoint or component when one already existed, or ignoring the sibling that already works. About 30.
3. Stopping at a plan, a diff in chat or "would you like me to" after the user said go. About 18.
4. Running a plan nobody reviewed. The owner asked "check the plan again" about 8 times, and once had to point out a whole missing subsystem.
5. Leaving out the closing gates. The owner appended them by hand 7 times in one week before they went into templates.
6. Adding a convention without updating the agent instruction files. About 8 requests in one month.
7. Describing how the system works from a stale branch or legacy code.
8. Planning from a paraphrase instead of the real ticket. 3 plans thrown out.
9. Claiming every reference to a removed feature is gone from a plan while some remain.

## Done when

- Explore mode: the report file exists at the path you gave, findings are ranked with `path:line` evidence, and `git status --short` shows no change except the report.
- Plan mode: the plan file has every template section filled or marked "none", the raw request at the top, the closing gates unedited, and a review log with at least two passes. `git status --short` shows only the report and the plan.
- The reply gives the TL;DR, both paths and the numbered questions with picks.

## Exceptions and limits

- Unattended runs (background, sub-agent, overnight): never ask. Take your pick on each question, record it under "Decisions taken", and still stop before build unless the brief authorized building.
- Interactive planning where priorities are unclear: a short interview before the plan is fine. The owner asked for one in 2026-04.
- If the user supplies the data and says to trust it, do not re-fetch it.
- With no git repository, skip the git commands and give absolute paths. State that the history check was not possible.
- This skill does not cover running the plan. A plan split across sub-agents goes to `delegation-briefs`. The PR flow goes to `ship-readiness`.
