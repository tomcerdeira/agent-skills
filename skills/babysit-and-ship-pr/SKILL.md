---
name: babysit-and-ship-pr
description: Sync and clean a pull request, check UI changes against the design system, then run babysit-pr and ship-pr, Use when the user asks to get it through CI and review and ship it once ready. Carries the same PR through sync, cleanup, fixes, merge, deployment verification, and branch cleanup.
---

# Babysit and ship PR

Coordinate the existing [pr-sync](../pr-sync/SKILL.md), [cleanup-pass](../cleanup-pass/SKILL.md), [babysit-pr](../babysit-pr/SKILL.md), and [ship-pr](../ship-pr/SKILL.md) skills. Read all four before starting. Follow their procedures rather than copying or replacing them. If a dependency is missing, locate its installed copy or report the missing skill.

Resolve the requested PR URLs, repository, base branch, head branch, and current head SHA. With no argument, use the current branch's PR if unambiguous. Keep that target through every stage. For multiple PRs, determine dependency order before starting.

An explicit request to run this combined skill authorizes babysitting and shipping the selected PRs. Continue across the handoff without asking for another generic "ship" confirmation. Automatic skill selection alone does not grant merge permission, and narrower user instructions or repository-specific approvals still apply.

## Prepare the branch

Bring each PR to its final content before babysitting, so CI and the review run on the head that ships.

1. Run `pr-sync` whenever the branch is behind its base, with or without conflicts. Stop after its pre-push gate. Do not push yet.
2. Run `cleanup-pass` in its default diff-scoped mode on the synced branch. Commit as it says. Do not push yet.
3. If the PR changes UI files, run the design gate from `ship-pr` Phase 1 now. Commit its fixes as their own commit. Do not push yet. If the gate blocks, report the blocker and do not run `babysit-pr` or `ship-pr` for that PR or its dependents.
4. Push once if any step changed the branch. `babysit-pr` owns the CI wait from here.

Do this per PR in dependency order. If a sync conflict needs judgment, report it like `pr-sync` does and continue.

`ship-pr`'s sync, cleanup and design gates are met for this head. Rerun them only when later fixes add code or the base moves. Rerun the design gate when a later fix touches a UI file.

## Run babysit-pr

Execute `babysit-pr` until it reports merge-ready or blocked. Keep its verification, batched fixes, and stopping conditions. If blocked, report the blocker and do not run `ship-pr` for that PR or its dependents.

At merge-ready, retain the verified head SHA and continue to `ship-pr`. The standalone babysitter's "say ship to merge" handback is already satisfied by the combined request.

## Run ship-pr

Execute `ship-pr` for the same PR. Recheck its gates against the current head. If cleanup, synchronization, or another push changes the head or invalidates readiness, return to `babysit-pr` for the new head before merging. Carry forward its failure history so switching stages does not reset its stopping conditions.

An empty check list is not proof of readiness. If the repository has no CI or review workflow required by the child skills, report that mismatch rather than waiting indefinitely or inventing a passing result. Apply only exceptions the user or repository instructions actually authorize.

Continue through deployment verification and cleanup. Respect repository restrictions on manual production transitions and preserve unrelated local changes. Remove only branch resources owned by this PR and safe to remove. A failed deployment leaves the PR merged but not verified shipped; report that state and do not merge dependent PRs while their prerequisite is broken.

In T3 Code, `babysit-pr`'s `watch_pull_request` covers the wait up to the merge, and the merge ends the watch. The deploy check after the merge is yours. Wait for it with `t3_background_wait` on one background command, not with a `sleep` loop.

Say what happens through every stage. Post one line when the branch is synced, cleaned and checked against the design rules, at each `babysit-pr` state change, when the PR merges, when the deploy for the merge commit is found, and when it is ready. Post nothing while the state is the same. The user should never need to ask whether it is still running.

Report each PR's final state, merge commit, verified deployment if applicable, cleanup, and any remaining blocker or user check. Do not collapse "merge-ready", "merged", and "deployed" into one success claim.
