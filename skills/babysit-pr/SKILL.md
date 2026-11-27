---
name: babysit-pr
description: Take a PR from draft to merge-ready and keep it there. Mark it ready, wait for CI and the Claude review, fix red checks and real review comments in batched pushes, and loop until CI is green, the review approves, and no thread is open. Stops before merging. Use when the user says "mark the PR ready", "make sure CI is green and the Claude review approves", "babysit the PR", or "get it ready to merge".
---

# Babysit PR

This skill does the waiting so the user does not have to poll. It ends in one of two states: merge-ready, or blocked with a reason. It never merges. Merging is `ship-pr`, and only on the user's explicit go.

Hard rules: never force-push. Never skip, disable, or delete a failing test or check to make it pass. Never resolve a review thread you did not address. Every command passes `-R <owner>/<repo>`.

## Before marking ready

1. For a UI change, the PR description must have its `Before and after` section, captured at the current head. If it is missing or older than the last push that changed a screen, add it first (use a `pr-visuals` skill if one is installed). The review blocks a UI PR without it.
2. The local checks the repo documents must pass first. Ready can start paid CI, so a known-red push wastes machine minutes.
3. The branch must be up to date with its base. If it is behind with conflicts, run `pr-sync` first.
4. Then `gh pr ready <n> -R <owner>/<repo>`.
5. Prove the run started. Marking ready can race the CI trigger, and every job then skips. Within a few minutes `gh pr checks <n>` must list checks for the head SHA, and the review job must be running or done, not skipped. If the checks are missing or the review skipped, start them again with an empty commit or a rerun of the review workflow. Do this before the loop.

## The loop

Repeat until the exit condition holds. If the host has a PR watcher that wakes you on check and review events, use it instead of a timer. Otherwise check every 5 minutes with a background wait or a scheduled wakeup. Do not stop to ask the user between rounds.

In T3 Code the watcher is `watch_pull_request`:

- Handle the checks and comments that already exist, then call it and end your turn. T3 Code sends a message when a check fails, the required checks pass, someone comments or reviews, or the branch conflicts.
- A wake is news, not a verdict. Read the gates yourself on the current head SHA each time.
- It reports conflicts, not a branch that is only behind. Check behind-base yourself before you say merge-ready.
- Only the thread that owns the PR watches it. A delegated child never calls it.
- Call `unwatch_pull_request` before you hand back, blocked or merge-ready, and before you ask the user a question. A watched thread shows as working and stays out of the user's inbox. A merge or a close ends the watch on its own.
- Never run a watch and your own polling loop on the same PR. They share one GitHub rate limit.

Say what happens. Post one line at each state change: marked ready, CI started, a check went red and why, fix pushed with the new SHA, all green, review approved. The user should never need to ask "and?". Post nothing while the state is the same.

1. **Read state.** Use the gate commands in `ship-pr` Phase 1: checks, review bot, unresolved threads. An empty check list is not green. Wait for checks to appear.
2. **Red check.** Read the failing log before changing anything.
   - GitHub Actions: `gh run view <run-id> --log-failed`.
   - Depot CI, when the repo has `.depot/workflows/`: `depot ci diagnose --run <run-id>`.
   - Retry once as a flake with no code change. If it fails the same way twice, it is real. Fix the cause.
3. **Review comments.** On Depot CI the Claude review posts as `depot-code-access`. Elsewhere it is `claude[bot]`. For each comment, decide real or not. Fix the real ones. Reply to the rest with the reason. Resolve each thread after the fix lands, using the GraphQL mutations named in `ship-pr`.
4. **Batch.** Collect every fix of one round into one push. Each push restarts all of CI.
5. **Screens changed by a fix.** When a fix push changes what a screen shows, update the before and after pictures for those screens once the preview of the new head is up.
6. **Verify the fix runs.** After a push, confirm the new head SHA is what CI is building: `gh pr view <n> --json headRefOid`. A check result for the old SHA proves nothing.

## Exit

- **Merge-ready.** Every check passes, the review bot finished and approved or has no open asks, zero unresolved threads, and the branch is not behind its base. Report it in one line with the head SHA and say "say ship to merge".
- **Blocked.** Stop after 3 rounds that fail the same way, or when the fix needs a product decision, a secret, or access you do not have. Report the check name, the error line, what you tried, and the one thing you need from the user.

## Report

Always end with a final message, even when a watcher did the waiting. One line per PR: `<PR url>  merge-ready @ <sha>` or `<PR url>  blocked: <reason>`. Add the number of fix rounds and whether the review bot ran or skipped.

## Related

- `pr-sync` when the branch is behind its base.
- `cleanup-pass` if the review asks for comment or dead-code cleanup.
- `ship-pr` to merge, after the user says so.
