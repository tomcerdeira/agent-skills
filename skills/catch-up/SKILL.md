---
name: catch-up
description: Bring the owner back up to speed on an old thread or PR, then either close the work out or bring it up to date. Checks live state first, decides drop or continue, and ends with a summary the owner can read in 15 seconds. Use when the owner says "catch up", "catch me up", "where was this", "is this still needed" or "what is the state of this" on an old thread, branch or PR. Do not use to write a document for another agent (use handoff), or only to merge the parent branch into a PR (use pr-sync).
---

# Catch up

The owner opens an old thread and has forgotten it. Get them back in with the least reading, or clear the work away if it is no longer needed.

## Permissions

"Catch up" lets you close this thread's own PRs and issues, stop what this thread started, and settle the thread on drop. It does not let you merge, force-push, rewrite history, or close or comment on a teammate's PR or issue. Ask for each of those.

## 1. Check live state

Fetch the remote. Read the PR, issue and default branch as they are now, not as the thread remembers them.

- Did our PR already merge or close?
- Does the problem still exist on the default branch? It may be fixed, removed, or replaced by newer code.
- Is a teammate further along, with a merged fix or a more advanced open PR?
- Is it still worth the owner's time?

Pick drop only when the evidence is clear. When the call is close, pick continue and say why.

## 2a. Drop

1. Close this thread's open PRs and the issues we opened, each with a one-line reason. If a teammate's open PR replaces ours, leave the shared issue open so their PR closes it.
2. If a teammate's PR replaces ours, draft a short comment for it: ours (link) is closed in favor of theirs, and they should tell the owner if theirs will not merge. Show the draft. Post it only after the owner says go.
3. Clean up what this thread started: dev servers, watchers, tunnels, temporary database branches, PR watches. Stop each one by the handle you recorded (task id, process id after you check its command, branch name). Never stop by port, process name or pattern. Leave shared data and the owner's uncommitted edits alone, and list them.
4. If every close succeeded, settle the thread. In T3 Code, call `unwatch_pull_request` for each watched PR, then `t3_thread_organize` with `settle` as the last tool call. Reply with what you closed and cleaned up. If any step failed, name it and leave the thread open.

## 2b. Continue

1. Read what changed on the base branch since this branch split from it. Look for changed APIs, moved or deleted files, and broken assumptions. A clean merge does not prove the code still fits.
2. If the goal still holds but the code no longer fits, do not update the branch. Name the smallest rewrite that would work, in the summary.
3. Otherwise run `pr-sync` to bring the branch up to date and get CI green. With no PR yet, merge the base into the local branch only when the worktree is clean. Leave uncommitted edits alone.
4. Leave the thread open and reply with the summary below.

## Summary

Plain words. No commit log, no diff walk-through.

- **What this is.** One sentence: the problem, and why it still matters.
- **Where it is.** PR or issue link, what is built, whether the branch is up to date or needs a rewrite, CI and review state now.
- **What is left.** One to three real blockers or tasks.
- **Next step.** One action or one decision, with your pick first.
