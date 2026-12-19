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
5. Prove the run started. Marking ready can race the CI trigger, and every job then skips. `gh pr checks <n>` must list checks for the head SHA, and the review job must be queued, running or done, not skipped. A watcher never wakes for checks that never start, so check this before you watch. If the list is empty, do the other work first, such as handling comments and naming what is pending, then read it once more. One wait of up to a minute before the second read is fine. A loop is not. If the checks are still missing or the review skipped, start them again with an empty commit or a rerun of the review workflow. Do this before the loop.

## How to wait

This is the rule for every wait on CI or a review, here and in the skills that point to it.

1. Finish the branch update and the push first. Decide how to wait once, after the last push. No wait starts on an empty check list, because no watch wakes for checks that never start. Prove the run started first, as step 5 of Before marking ready says, after every push.
2. In T3 Code the watcher is `watch_pull_request`:
   - Handle the checks and comments that already exist. Read a failed job's log with `ci_logs` before you fix anything.
   - Name what is pending: which check, or which review. Then call `watch_pull_request` if the watch is not on yet, and end your turn. The watch stays on across wakes, so never call it again on a wake. T3 Code sends a message when a check fails, the required checks pass, someone comments or reviews, or the branch conflicts.
   - A wake is news, not a verdict. Read the head SHA again with `gh pr view <n> -R <owner>/<repo> --json headRefOid`, since it may have moved. Then read the gates yourself on that SHA.
   - It reports conflicts, not a branch that is only behind. Check behind-base yourself before you say merge-ready.
   - Only the thread that owns the PR watches it. A delegated child never calls it. It reports the pending state to the owning thread and stops.
   - Call `unwatch_pull_request` before you hand back, blocked or merge-ready, and before you ask the user a question. A watched thread shows as working and stays out of the user's inbox. A merge or a close ends the watch on its own.
   - No sleep, no loop, no `gh pr checks --watch` and no timer for a PR wait. A watch and your own polling on the same PR also share one GitHub rate limit.
3. On a host with no PR watcher, make one blocking call: `gh pr checks <n> -R <owner>/<repo> --watch` or `gh run watch <run-id> -R <owner>/<repo> --exit-status`. Run it in the background when CI outlasts the command timeout. Never a sleep loop.
4. A wait for a deployment is a different wait. Keep it apart from the PR wait. Use what the skill that deploys already uses, as one wait on one condition, not a sleep loop.

## The loop

Repeat until the exit condition holds. Wait between rounds as How to wait says. Do not stop to ask the user between rounds.

Say what happens. Post one line at each state change: marked ready, CI started, a check went red and why, fix pushed with the new SHA, all green, review approved. The user should never need to ask "and?". Post nothing while the state is the same.

1. **Read state.** Use the gate commands in `ship-pr` Phase 1: checks, review bot, unresolved threads. An empty check list is not green. Prove the checks started as step 5 of Before marking ready says, then wait as How to wait says.
2. **Red check.** Read the failing log before changing anything.
   - T3 Code: `ci_logs` with the check name.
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
