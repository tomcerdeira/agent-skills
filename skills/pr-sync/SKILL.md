---
name: pr-sync
description: Bring a PR branch up to date with its parent branch. Merge parent INTO the branch, resolve conflicts without regressions, and drive CI to green. Use when the user asks to sync or update branches with main/master, resolve PR conflicts, or get PRs mergeable. Never merges the branch into the parent.
---

# PR sync

Direction is sacred: parent → branch, always. Never merge the branch into its parent, never rebase, never force-push, never checkout the parent to work on it.

Two more hard rules from recorded incidents. Never `git stash` on a tree other agents may be working in. A stash once swept up concurrent work mid-round. Use a separate worktree when the checkout is shared. In multi-repo lanes, verify `pwd` and repo identity at the start of each lane and before every push. Cross-repo cwd mixups are a recorded failure mode.

## Scope resolution

- Default: the current branch or worktree and its open PR. `gh pr view --json number,baseRefName,mergeStateStatus`.
- Arguments may name other PRs by number or URL, branches, or worktree paths. Sync those instead. Multiple PRs: run one lane per repo, in parallel if your environment supports subagents. Use worktrees when a checkout is busy or other agents are active on it.
- Base branch comes from the PR, `baseRefName`. Do not assume `main`. Some repos use `master`.

## Per-repo sequence

1. **Assess.**
   ```
   git fetch origin -q
   git rev-list --count HEAD..origin/<base>
   git log origin/<base> --oneline -20 --not HEAD
   ```
   The count says how far behind the branch is. The log lists the incoming commits.
2. **Preview the conflict surface before merging.**
   ```
   git merge-tree --write-tree --name-only origin/<base> HEAD
   ```
   Read the conflicted files' incoming changes first so resolutions are informed, not reactive.
3. **Merge.** `git merge origin/<base> --no-edit`, then count conflicts: `git status --short | grep -c "^UU"`.
4. **Resolve conflicts file by file.**
   - Understand both sides. The resolution must preserve the branch's intent AND the parent's fixes. Only fix what the merge introduced. Pre-existing baseline failures are out of scope.
   - Generated files and manifests: take `--theirs` then REGENERATE with the repo's script. Never hand-merge generated content.
   - Files deleted on the parent: `git rm` them. Grep the branch for now-dangling references to the deleted symbols.
5. **Gate before pushing.** Run the repo's typecheck plus targeted tests for the areas the merge touched. If a pre-push hook already runs the typecheck, run only the targeted tests. Compare against the repo's known pre-existing failure baseline. Only merge-introduced failures block. For risky merges, verify a clean build in a throwaway detached worktree. `git worktree add /tmp/<repo>-premerge <sha>`. Remove with `--force` after. Some repos' hooks break headless worktree ops. If a worktree or checkout fails on hooks, retry with `-c core.hooksPath=/dev/null`.
6. **Push.** Plain `git push`. If husky hooks do not run headless, push with `env -u HUSKY git push` so they do. Never use `--no-verify` here. It skips the typecheck and the comment gate, and both exist to stop this push when it is wrong.
7. **Verify green.**
   ```
   gh pr checks <n> | awk -F'\t' '$2!="pass" && $2!="skipping" {print $1": "$2}'
   gh pr view <n> --json mergeStateStatus,mergeable
   ```
   Empty output from the first command means green. Wait for CI as How to wait in `babysit-pr` says, once this wave's push is done. If the branch is behind its base again before you wait, go to step 8 first. A delegated lane does not watch. It reports the pending checks to the owning thread and stops.
8. **Wave loop.** The base can move while you work. Re-check `git rev-list --count HEAD..origin/<base>`. If behind again, repeat from step 1. Exit when behind=0 AND mergeStateStatus is CLEAN, or BLOCKED only on reviews. Cap at about 5 waves. If the base keeps moving, report instead of looping forever.

## CI triage

- Trap: a PR with conflicts shows no CI runs at all, and a draft PR shows none in repos that skip drafts. Check `mergeable` and `isDraft` before interpreting missing checks as green.
- Failure logs, GitHub Actions: `gh run list --branch <branch> --limit 1 --json databaseId` then `gh run view <id> --log-failed`. Some CI mixes multiple runners' markers, bun `(fail)` and vitest `❯`. Grep for both.
- Failure logs, Depot CI, when the repo has `.depot/workflows/`: `depot ci run list --repo <owner>/<repo> --pr <n>`, then `depot ci diagnose --run <run-id>` for grouped failures and `depot ci logs <attempt-id>` for the full log. `gh run` does not see Depot CI runs.
- Flake protocol: retry once before treating a failure as real. GitHub Actions: `gh run rerun <id> --failed`. Depot CI: `depot ci retry <run-id> --job <job-id>`. Flake signatures: passes in isolation, failing test NAMES churn between identical runs.
- Known permanent-fail or by-design-skipped checks, a review bot reporting "skipping", count as pass. Note them. Don't chase them.

## Report

Per repo: commits pulled in, count plus notable ones, conflicts and how each was resolved, tests run and their result vs baseline, final CI/merge state. Flag anything you resolved with judgment, not mechanically, so the user can double-check it.
