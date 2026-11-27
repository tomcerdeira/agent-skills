---
name: ship-readiness
description: Takes a written code change to "safe to merge" and, only when the user says so, merged. Covers the owner's PR flow (one branch and at most one PR per repo, draft first, follow-ups on the same PR, sync with the default branch, cleanup pass, mark ready, fix CI and real review comments in batched pushes, squash-merge on green checks and an approved head, delete branch and worktree), the pre-merge risk report with a confidence percentage and rollback, and a runbook for high-risk production changes such as cutovers, infrastructure applies, env changes and migrations on live systems, with an explicit go step. Use when the user says "open a PR", "sync the PR", "mark it ready", "babysit", "get CI green", "how confident are you", "can this regress", "is it good to merge", "ship it", "squash and merge", "cut over", "apply to prod" or "sync the env vars". Do not use to prove a change works in the real flow (use prove-it-works) or for data scripts and backfills (use safe-data-change).
---

# Ship readiness

This skill moves a change from "code written" to "safe to merge", and to merged when the owner says so. Most mistakes here are not bad code. The agent took a git or production step nobody asked for, marked a PR ready with work still open, or merged on partial green. The owner decides every merge from a short risk report, so the agent writes that report without being asked.

If the repository or team has its own skill or runbook for this job, follow that one and use this skill only to fill gaps.

## When to use

- A change is written and needs a branch, a PR, a sync, a cleanup pass or review fixes.
- The owner asks how confident you are, what could break, or whether it is good to merge.
- The owner says babysit, get CI green, ship, or squash and merge.
- A cutover, infrastructure apply, env change or migration on a live system is next.

## When not to use

- Proving the change works in a browser, on a preview or after deploy. Use `prove-it-works`.
- Writing or running a data script, backfill or repair. Use `safe-data-change`.
- A request to explore or explain. That is read only, so stop at the report.

## Which steps need the owner's go

The go must be the owner's words in this conversation, for this task. A later message overrides an earlier one.

| Step | Counts as a go | Does not count |
|---|---|---|
| Commit, push to your own branch, open a draft PR | "push", "open a PR", "start work" | "implement", "fix it", "so I can check it" |
| Mark ready | "mark it ready", "babysit", "ship" | "set up previews", "try it on a preview" |
| A second PR in the same repo | the owner agrees to the reason you gave | your own judgment |
| Merge | "merge", "ship", "squash and merge", "ship when green and approved" | your risk report, "looks good", "is it ready?" |
| Merge past a red or pending check | the owner names the check, or says merge anyway for this PR | a waiver given on another PR |
| Push to the default branch | the owner says so for this fix | a solo repo alone |
| The irreversible step of a production change | a go after the owner has seen the plan | a handoff note, a ticket, a go for the prep |

- A chain order such as "babysit and ship it" covers every step in it. Do not ask again inside the chain.
- On a PR branch that an authorized flow already owns, push verified fixes without asking. Holding them back is also a mistake.
- Unattended, never ask. Do every step the go covers, queue the rest last, and list them in the report.

## Procedure

Open and iterate:

1. Verify where actions land. Use absolute paths or the tool's repo flag, and confirm repo identity and the current branch in the same command as the commit or push. Never rely on an earlier `cd`.
2. If an open PR for this feature exists, work on it. Otherwise fetch, branch from the current default branch with the owner's prefix, and use a separate worktree when another agent may share the repo. Never commit to a teammate's branch.
3. Open the PR as a draft. The owner prefers drafts because CI and bot review often skip them, and on billed CI each push to a ready PR costs money.
4. Commit once per logical change. Stage files by explicit path. Push at the end of a phase, not after every commit. Put later fixes for the same feature on this PR.

Get it ready:

5. Sync. Merge the default branch into the PR branch; do not rebase or force-push a shared branch. In a conflict, treat the default branch as the source of truth and keep teammates' later changes. Then check that your feature and the new default-branch features both still work.
6. Run a cleanup pass on the diff. Remove debug logs, scratch scripts, test routes, evaluation notes, oversized fixtures, and code the change made unused. Change no behavior.
7. Re-read the agreed scope from the conversation and the ticket, and confirm the changed files match it.
8. Rewrite the PR title and description to match what the branch does now. For multi-repo work, add a release checklist with migrations, env vars and merge order.
9. List what is still open: untested paths, env vars, merge order, decisions. Do the items that need no decision. If nothing is open, say so.
10. Run lint, typecheck and tests locally through the repo's pre-push hook. Never use `--no-verify`.
11. Fill in [assets/merge-risk-report.md](assets/merge-risk-report.md) for each PR in the set. Fix every caveat you can before you show it.
12. With a go, mark the PR ready. Do steps 5 to 11 on every PR in the set first.

CI and review loop:

13. Wait for every required check on the head commit. An empty check list is not green. On a failure, read that check's log. Say whether the PR caused it or it also fails on the base branch. Reproduce only that gate locally and fix it. Rerun a known flaky test once; a second failure is real.
14. Check each review comment, human or bot, against the code. Fix the real ones. Reply in the thread to the wrong ones and say why. Leave no thread without an answer. If a reviewer repeats one class of issue, fix that class in the whole diff.
15. Batch all fixes into one push, then repeat 13 and 14 until checks are green and the head is approved.

Merge and close out:

16. Merge only when all of these hold. The base is the branch that deploys, or the agreed stack parent. Every required check is green on the head commit. The required reviewer, if the repo has one, approved that same commit. Every thread is fixed or answered. The risk report is current. The owner gave the merge go.
17. Squash-merge. Confirm the PR shows as merged and closed.
18. Delete the remote branch, the local branch and the worktree. If the remote branch is already gone, prune refs instead of retrying. Bring the owner's main checkout up to date.
19. Hand over to `prove-it-works` to confirm each deploy target serves the merge commit. "Ship" is not done before that.

For a cutover, infrastructure apply, env change on production or a migration on a live system, open [references/production-change-runbook.md](references/production-change-runbook.md) before any prep, and fill in [assets/production-change-plan.md](assets/production-change-plan.md).

## Decision rules and tradeoffs

- One branch and one PR per repo per task is the default. Split only for uneven risk, a separate rollback or deploy order, or a major dependency upgrade, and say which. The owner has also chosen one large PR, ordered passes with a PR each, and combining a queued stack, so the right split is unresolved. The owner accepts a split for its reason, not for a PR count.
- The owner shipped PRs at about 90% confidence. Below that, name the checks that would raise the number and run them before you ask to merge.
- Red checks: strict by default. If a check also fails on the base branch, show that evidence. Merge past it only with the owner's word naming that check. Note it in the PR and open a separate fix. Never skip or delete the test.
- Stacked PRs: merge a child only into its parent. Never merge the parent into the default branch without a go for that PR. Retarget dependent PRs before you delete a base branch.
- Merge a backlog of bot PRs one at a time. Each merge can make the next one stale.
- After a sync where both sides added items to a counted list, recount every hardcoded total from the real files. A clean merge can still leave a wrong count.
- Rollout control is merge timing. Do not add a feature flag or a parallel path to hold a change back; leave the PR open. The rollback is reverting the squash commit.
- Do not invent a soak or a calendar wait before merge. Name the evidence the wait would produce, and offer the shortest wait that produces it.
- Commit with the repo's configured author. Never set a different email.

## Common failures (ranked)

Mistakes the owner corrected rank first. Some counts are repeated standing requests instead of corrections. All counts are approximate, and sources overlap, so they do not add up.

1. Committed, pushed, merged or shipped without a go. This includes reading a readiness talk as a merge order, and shipping when the owner asked only for previews. About 30.
2. Marked a PR ready with work still open: no sync, no cleanup pass, a stale description, open items not listed. The owner asked for this pre-ready pass about 40 to 50 times.
3. Opened a new PR when the change belonged on the open one. About 15.
4. Over-scoped production changes, such as syncing every env var or applying from a stale local file. About 10.
5. Acted on the wrong target: merged into an experiment branch, merged a stack parent early, retried in the wrong directory, set a hand-made commit email. Only 4 cases, but each one forced a revert or broke a deploy.
6. Stopped on red CI. The agent paused on a known cause, reported a red check as the end state, or called a PR mergeable before its head was approved.
7. Debug output and one-off files pushed in the PR.
8. The opposite of 1: left verified fixes unpushed on a branch an authorized ship flow owned.

## Done when

Show all of these:

- For "ready": the sync commit, the cleanup pass result, the local lint, typecheck and test output, an up-to-date description, and the filled risk report for each PR.
- For "merged": the head SHA, each required check green on that SHA, the approval on that SHA, the merge commit, and proof that the branch and worktree are gone.
- For a production change: the plan file, the quoted go, and the read-back from the running system.
- A list of every PR and branch you touched, with links, and every step still waiting for the owner.

## Exceptions and limits

- With no PR host or no CI, run the checks locally, show the output, and say that no CI gated the change.
- In a solo side project, the owner sometimes asks for a direct push to the default branch. Do it only when the owner asks for that fix, and say that CI did not gate it. Team repos have used branch plus PR since about 2026-05, and in 2026-08 the owner wrote it down as a rule: nothing goes straight to a team repo's default branch.
- Until early 2026 the owner opened PRs personally. Now the agent opens them as drafts. Merging was always the owner's call.
- Where CI is free and fast, "push until green" is fine. Batched pushes matter where CI is billed per run.
- This skill does not cover proving behavior or post-deploy health. Those belong to `prove-it-works`.
