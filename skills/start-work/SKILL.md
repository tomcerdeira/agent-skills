---
name: start-work
description: Open a new piece of work the standard way. Fresh branch from the default branch, a linked worktree, an empty commit, a pushed branch, and a draft PR, one per repo, then does the work and returns PR and preview links. "Setup only" stops after the PRs. Use when the user says "create a new branch + worktree + PR for X", "start work on X", "set up a branch for X", "create a branch+PR for X", or names a ticket and repos to begin.
---

# Start work

The opening move of most sessions. Run it all without asking. By default it sets up the branches and PRs, then does the work. If the user says "setup only", "just the branch", or "don't build yet", stop after the PRs.

Hard rules: never branch from the current branch unless the user said to. Never reuse an existing worktree or branch with the same name. Stop and report instead. Every git command uses `git -C <abs>`. Never commit onto someone else's branch.

## Inputs

- **Work.** One line describing the change. It becomes the PR title. Derive `<slug>` from it, kebab-case, 3 to 5 words.
- **Repos.** Default: the repo of the current directory. Arguments may name others by folder basename or absolute path. Resolve each to its main checkout:
  ```
  repo=$(dirname "$(git -C <path> rev-parse --path-format=absolute --git-common-dir)")
  ```
  Do not use `--show-toplevel`. Inside a linked worktree it returns that worktree, and the new worktree would nest inside it.

  When the user describes the work without naming repos, find the repos it must change before step 1. One branch and one PR per changed repo, never more. No PR in a repo the work does not change.
- **Branch.** Default `feat/<slug>`. Use `fix/` for a bug. Same branch name in every repo of one piece of work.
- **Ticket.** If the user named a Linear id such as `ABC-123`, put it in the branch name and the PR body.

## Per-repo sequence

Run repos as parallel lanes if your environment supports it, otherwise in sequence.

1. **Default branch.**
   ```
   git -C <repo> fetch origin --prune
   base=$(git -C <repo> symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's#^origin/##')
   [ -n "$base" ] || base=$(gh repo view <owner>/<repo> --json defaultBranchRef --jq .defaultBranchRef.name)
   ```
   Some clones have no `origin/HEAD`, so the first read can be empty. It is `master` in some repos and `main` in most. Never guess. Read it.
2. **Collision check.**
   ```
   git -C <repo> branch --list <branch>
   git -C <repo> ls-remote --heads origin <branch>
   gh pr list -R <owner>/<repo> --head <branch> --state all --json state,url --jq '.[] | "\(.state) \(.url)"'
   ```
   - An `OPEN` PR means the work already started. Return its link and stop that lane.
   - A local or remote branch with no open PR may hold unpushed or unfinished work. Stop that lane and report it.
   - Only `MERGED` or `CLOSED` PRs and no branch means old work used the name. Add `-2`, then `-3`, and check again. Use the final name in every repo.
3. **Worktree.** One folder per piece of work, one subfolder per repo, next to the main checkouts:
   ```
   wt=<parent of repo>/worktrees/<slug>/<repo basename>
   git -C <repo> worktree add -b <branch> "$wt" origin/<base>
   git -C "$wt" branch --unset-upstream 2>/dev/null
   ```
   Branch from `origin/<base>`, not the local base. The local copy can be days stale.
4. **Empty commit and push.** GitHub refuses a PR with no diff. Push before setup. Setup installs the repo's pre-push hooks, and they would run a full lint and typecheck on an empty commit.
   ```
   git -C "$wt" commit --allow-empty -m "chore: start <slug>"
   git -C "$wt" push -u origin <branch>
   ```
   Commit with the repo's configured identity. Never pass `-c user.email=`. If a hook does block this empty commit, `--no-verify` is allowed for this one push only. Every later push runs the hooks.
5. **Draft PR.** Always draft. In repos that skip CI for drafts, later WIP pushes cost nothing.
   ```
   gh pr create -R <owner>/<repo> --draft --base <base> --head <branch> \
     --title "<type>: <work>" --body "<one paragraph: goal, done-criteria if the user gave any, ticket id>"
   ```
6. **Verify.** `gh pr view <branch> -R <owner>/<repo> --json url,isDraft,baseRefName`. It must say `isDraft: true` and the right base. In T3 Code, call `link_pull_request` with the URL as your next step, or `link_pull_requests` for several. The thread then shows each PR's status and settles when they merge.
7. **Setup.** If the repo's AGENTS.md or the user's instructions name a worktree setup command, run it now. Never symlink `node_modules` or `.next` from the main checkout. Do not copy `.env` files unless the user said to. A setup failure does not undo the PR. Report it with the PR link.

## Link sibling PRs

When one piece of work opened PRs in two or more repos, add the others to each PR body:
```
body=$(gh pr view <n> -R <owner>/<repo> --json body --jq .body)
gh pr edit <n> -R <owner>/<repo> --body "$body

Related: <other PR url>, <other PR url>"
```

## Report

Post the PR links as soon as every lane passes step 6. Do not wait for setup.

One line per repo: `<repo>  <PR url>  <worktree path>`. Add the setup result when it finishes. Then one line with the done-criteria: the ones the user stated, or the ones you take from the request. Ask only if the request is too vague to build. In setup-only mode, stop here. Otherwise continue to "Do the work".

## Do the work

The default. Skip it only in setup-only mode.

1. Build in the worktrees from step 3. Follow each repo's AGENTS.md. Commit in focused commits on the lane's branch. If the work needs a repo that has no lane, open one with the per-repo sequence. Never open a second PR in a repo.
2. Before each push, run the repo's typecheck, lint, and the tests near the change. If the worktree setup command disables git hooks, push in a way that lets the pre-push hooks run.
3. Keep every PR a draft. Rewrite its body: what changed, how it was checked, what is left.
4. For a user-visible change, run `browser-verify` against the preview before you call it done. If the change needs a backend preview too, the `preview` skill wires the frontend preview to it. Then put before and after pictures in the PR description, or a recording for a changed flow (use a `pr-visuals` skill if one is installed). Do it again after each later push that changes a screen.
5. When the work comes from pasted page feedback and it asks to move, rename, or restyle something, check who last set it: `git log origin/<base> -S'<the class or string>' -- <file>`. If a PR from the last few days set it, tell the user who and when, and ask before you reverse it.

### Preview links

Vercel posts a GitHub deployment for each pushed commit. Read the one for the PR's head commit:
```
sha=$(gh pr view <n> -R <owner>/<repo> --json headRefOid --jq .headRefOid)
for id in $(gh api "repos/<owner>/<repo>/deployments?sha=$sha" --jq '.[].id'); do
  gh api "repos/<owner>/<repo>/deployments/$id/statuses" --jq '.[0] | "\(.state) \(.environment_url)"'
done
```
- Filter by `sha`, not `ref`. Vercel sets `ref` to the commit, so a branch-name filter returns other commits' deployments.
- `in_progress` means the build still runs. Check again until it says `success` or `failure`. Report a `failure` with its build log.
- No deployment for the head commit means the repo has no automatic preview. Report "no preview". Do not make a manual preview unless the user asked.

### Report after the work

One line per repo: `<repo>  <PR url>  <preview url or "no preview">`. Then the checks you ran and their result. Then these two lines, always:

- `Browser check: done on <url> at <sha>`, with what it showed, or `Browser check: not done because <reason>`.
- For a UI change, `Before and after: in the PR at <sha>`, or `Before and after: not captured because <reason>`.
- `Left to do: <list>`, or `Left to do: nothing`. Include anything you did not verify.

The PRs stay drafts. `babysit-and-ship-pr` takes them from here.

## Related

- `babysit-pr` takes the PR from draft to green and approved.
- `ship-pr` merges it and cleans up the worktree.
