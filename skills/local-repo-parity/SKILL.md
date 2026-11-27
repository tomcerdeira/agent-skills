---
name: local-repo-parity
description: Bring local git clone(s) to match their remotes. Fetch and fast-forward so nothing remains to pull, then delete leftover files and folders the remote already removed, including ignored junk that git pull leaves behind. Use when the user asks for local-repo-parity, to sync or update local repos, pull latest, clean leftover deleted folders, or make a checkout match remote.
---

# Local repo parity

`git pull` updates tracked files. It does not remove ignored leftovers inside directories the remote deleted, so `src/old-feature/node_modules` can sit there for months while `git status` stays clean. This skill deletes those leftovers.

This is not `pr-sync`. Do not merge a parent into a PR branch here. This is not `ship-pr` cleanup. Do not delete local feature branches here.

Hard rules: never `git stash`, never `reset --hard` on a dirty tree, never `clean -x` or `-fdx` (that deletes `.env`), never force-push. Every git command uses `git -C <abs>` after you print the toplevel. Wrong-directory git is a recorded failure mode.

## Scope resolution

- Default: the git repo of the current working directory.
- Arguments may name other repos by absolute path or folder basename. `all` means every workspace git root. Discover those from the workspace, not by walking `$HOME`.
- Multiple repos run as separate lanes. Parallel if your environment supports subagents, sequential otherwise. Verify `pwd` and toplevel at the start of each lane.
- `aggressive` also runs `git clean -fd` for untracked files after a dry-run. Still never `-x`.
- Sync the checked-out branch to its upstream. Do not switch to `main`/`master` unless the user said to.

## Per-repo sequence

1. **Identify.** Print `git -C <abs> rev-parse --show-toplevel` and the current branch. Stop if this is not a git repo.
2. **Assess, then fetch.** Do not pull yet.
   ```
   git -C <abs> status --porcelain
   git -C <abs> fetch origin --prune
   git -C <abs> rev-parse --abbrev-ref @{u}     # fail = no upstream
   git -C <abs> rev-list --count HEAD..@{u}     # behind
   git -C <abs> rev-list --count @{u}..HEAD     # ahead
   ```
   If `@{u}` is missing, try `origin/<branch>`, then `origin/HEAD` only when the current branch is already the default branch. Otherwise stop and report.
3. **Stop instead of destroying work.**
   - Tracked dirty (any porcelain line except `??`): stop that repo. Do not stash. Do not reset.
   - Ahead or diverged: stop. Local commits are not yours to drop. If this is a PR branch that needs the parent merged in, hand off to `pr-sync`.
   - Other worktrees on the same checkout: stop if they look mid-write.
4. **Fast-forward only.** If behind and clean: `git -C <abs> merge --ff-only @{u}`. If that refuses, stop. Never rebase here.
5. **Ghost sweep.** Remote deletes leave ignored files behind. Run the script next to this skill, dry-run first:
   ```
   scripts/ghost-sweep.sh <abs>
   scripts/ghost-sweep.sh <abs> --apply
   ```
   Apply `GHOST` lines. `MIXED` dirs still have never-in-git files. The script removes junk and leftover deleted paths inside them and leaves the local files. Never delete `PROTECT` (`.env`, keys, root `node_modules`). Report `LOCAL` lines. Those were never in git, so leave them unless the user passed `aggressive`.
6. **Aggressive only when asked.** `git -C <abs> clean -nd -e .env -e '.env.*'`, then `git -C <abs> clean -fd -e .env -e '.env.*'`. Never `-x`. Secrets stay.
7. **Submodules.** If `.gitmodules` exists: `git -C <abs> submodule update --init --recursive`. Do not `reset --hard` inside them.
8. **Verify.**
   ```
   git -C <abs> rev-list --count HEAD..@{u}     # must be 0
   test "$(git -C <abs> rev-parse HEAD)" = "$(git -C <abs> rev-parse @{u})"
   scripts/ghost-sweep.sh <abs>                 # no GHOST lines
   ```
   The sweep reads deletion history. Large repos can take a few seconds. That is not a hang.

## Report

Per repo: branch, start SHA, end SHA, commits pulled (count plus notable subjects), ghosts deleted, `LOCAL` leftovers left in place, local branches whose upstream is `[gone]`, and any repo you stopped with the reason. Do not delete those local branches. That is `ship-pr` cleanup. If behind is not 0, the lane failed.
