---
name: behavior-preserving-refactor
description: Runs cleanups, refactors, simplifications, file splits, layout moves, language ports and dead-code removal with zero behavior change. Freezes what callers see, lists ranked opportunities read-only before touching code, works in small gated slices, proves code, config, env vars, indexes or infrastructure unused before deleting them, removes old paths instead of keeping both, and reviews the result against the owner's code-shape preferences. Use when the user says "refactor", "clean up", "simplify", "no regressions", "remove dead code", "is this used", "split this file", "move into features", "port this to <language>", "over-engineered", or asks for a cleanup pass before merge. Do not use for finding the cause of a bug (use root-cause-debugging), for changes that are meant to alter behavior, or for branch, PR and merge flow.
---

# Behavior-preserving refactor

This skill makes structural work safe to review. Callers must not notice the change. The owner's most frequent corrections in this area were duplicated logic left beside a reused helper, restating comments, behavior lost or added during a "cleanup", and deletions backed by a passing build. The procedure below blocks each of those before it reaches a diff.

If the repository or team has its own refactor or cleanup skill or runbook, follow that one and use this skill only to fill gaps.

## When to use

- A cleanup, simplification or restructure where the user wants the same behavior.
- Splitting a large file, moving code into a new folder layout, merging near-copies.
- Porting code to another language, runtime or framework.
- Removing code, dependencies, config, env vars, indexes, jobs or deployed resources believed unused.
- The cleanup pass at the end of a feature, once the behavior works.

## When not to use

- Finding why something fails. Use `root-cause-debugging`.
- A requested behavior change. Do it as its own step, outside the refactor.
- Before the feature works. The owner wants it working first, then cleaned.
- Branch, PR and merge decisions.

## Procedure

1. Write the goal in one line and the hard rule under it: no behavior change. Then freeze the contract. List what callers can observe: routes, response shapes, status codes, error text, field names and casing (keep snake_case wire fields), exported names, CLI flags, stored formats, events, and every UI control and mode. This list is the checklist for step 9.
2. List opportunities read-only before you edit anything. Group them from easy and zero-risk to large, and give each one its risk and how you will prove it safe. Show the list and wait for a pick if a person is reachable. Unattended, do only the zero-risk group and report the rest.
3. Pin current behavior for every item that is not trivially safe. Write characterization tests at the public boundary, or record outputs of the old code on a fixed set of real inputs. For a service other services call, save responses to the same requests so you can diff them later.
4. Run `git log -n 20 --format='%h %ad %s' --date=short -- <paths>` on the code you will move. Note what the recent commits added, and confirm each of those behaviors after the move.
5. Do one slice. Moving code and changing logic are separate slices: move first with zero behavior change, change logic later. For a new pattern across many modules, convert one feature as a proof of concept and get the shape approved before the rollout. Temporary duplication between slices is fine if you name the slice that removes it.
6. Gate the slice. Run tests, lint, typecheck and build for every touched package. Diff recorded outputs or responses against the new code. Fix lint warnings in the area, including old ones, or say plainly that you left them.
7. Remove anything new that slipped in: a mode, a parameter, a fallback, a cache, a retry. Write each one down as a separate proposal. If you found a bug, do not fix it in this slice. Report it with the evidence.
8. Delete what the slice made redundant. Before you delete any code, config, env var, dependency, index, table, job, route or resource, open [references/prove-unused.md](references/prove-unused.md) and complete its checklist for that item. Delete fully: code, config, dependency, docs, tests that only covered it. Never comment code out.
9. Review the diff against [references/code-shape-review.md](references/code-shape-review.md). Open it every time, before you report. Then walk the contract list from step 1 and mark each item confirmed, with how.
10. Count lines with `git diff --shortstat <base>`. A cleanup should delete more than it adds. If it grew, explain the growth by category.

## Ports to another language or runtime

- Keep the same sections, names and order as the old code, so a side-by-side read lines up.
- Use the target's common library and the vendor's official client, not a niche one.
- Run the same real inputs and the same end-to-end flow through both versions and diff the outputs. Audit every difference against the old code.
- Change behavior only after parity is shown. A system rebuild is different: it keeps behavior but may change the data model. Never combine a storage engine move with a schema change.

## Simplifying an over-built subsystem

When the user says a system is over-engineered, or asks why there are so many of something, explore read-only first and implement nothing until asked.

1. Write what the system is for in one sentence. Trace one real input to its real output, step by step.
2. List every storage structure, workflow, queue and layer, and say in plain words why each exists.
3. Test whether one simple structure covers the real invariants, such as dedupe, leases and concurrency.
4. Use execution data. A workflow that needs no durability becomes a scheduled job. A best-effort side effect, such as a chat notification, becomes a direct call.
5. Check each change against the runtime. In-memory state does not survive serverless invocations or replays.
6. Write the findings to one doc, then run the agreed changes as slices through the procedure above.

## Decision rules and tradeoffs

- "No regressions" is a hard rule. If you cannot prove an item safe, drop it from this pass and list it as deferred.
- Remove old paths instead of keeping both. Change internal endpoints in place, rename unreleased routes without redirects, and add no shims or feature flags. Exception: a path live users or outside clients depend on, or a cutover a code revert cannot undo. Then run new and old side by side for a bounded time, keep only the bridge users need, and delete the old path fully once nothing calls it.
- Two helpers that look the same may differ on purpose. Diff their behavior first, such as the return on bad input or the base URL. If they differ on purpose, keep both and write the reason where the next audit will see it.
- Before you remove an odd patch, guard or workaround, find why it exists with `git log -S '<text>'` and the PR that added it.
- In a hotfix or an area with heavy recent churn, take the smallest diff that touches nothing else. Save the larger restructure for its own pass.
- A temporary feature goes in its own folder with a short note of the glue lines to remove, so deleting it is one folder.
- Tests in a refactor. Keep tests that guard a public boundary, a contract, a stored shape, security, money, data loss or a named past bug, one or two per behavior. Delete tests that check a constant, copy production logic, mock your own code or duplicate another case. When you move tests, change files and names only and never edit assertions in the same slice. If a suite passes in a blink, break the code once to prove it can fail.
- Coverage is unresolved. The owner's kept rules file says 80 percent. The owner's 2026-10 and later practice deletes tests that pin implementation, and in 2026-09 the owner said to respect the coverage gate while pruning. No source says what the gate is now. Do not raise or lower the repo's configured gate. If pruning would drop below it, stop and report the numbers.

## Common failures (ranked)

Counts are approximate and overlap.

1. A duplicate copy of a parser, helper or constant instead of reuse, or reuse that leaves the old copy behind. At least 78 requests for DRY code.
2. Restating comments added or left in. At least 36 requests.
3. Behavior or scope changed inside a cleanup: controls removed, a new mode added, a bug fix mixed in. 14 corrections, and "no regressions" in 33 to 52 prompts.
4. Code placed against the repo's layout and layers. About 13.
5. Pass-through layers, wrappers, caches or abstractions the job did not need. About 9.
6. The whole rewrite in one pass instead of slices. About 9 requests for smaller steps.
7. Deletion on weak evidence: a passing build, a full-path grep, a code-graph tool. 6 challenges; in one audit 4 of 9 "dead" routes were live.
8. Old paths kept beside new ones, or code commented out instead of deleted. 6.
9. Sibling paths missed after a shared change. 4.
10. An audit that finds nothing to remove in a large old set, accepted as true.

## Done when

The report shows:

- The contract list from step 1 with each item marked confirmed and how.
- Gate output for each slice: tests, lint, typecheck, build.
- Before and after output or response diffs for every risky item, or characterization test runs.
- For each deletion, the filled evidence row from the prove-unused checklist.
- Added and removed line counts, and the reason for any growth.
- Deferred items, proposals for new behavior, and bugs found, each listed apart from the done work.

## Exceptions and limits

- If the repo has its own layout or conventions, follow them over the owner's preferences in the code-shape reference.
- If the owner asks for one combined change, skip the one-slice-per-step split but keep every gate.
- With no test runner, do not install one for this. Run real inputs through old and new code and diff the outputs.
- If a consumer may exist where you cannot search, such as another team's repo or an outside client, report it and do not delete.
- Unattended, never ask. Do the zero-risk group only and note each call you made in the report.
