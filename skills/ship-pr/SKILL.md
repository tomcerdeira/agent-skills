---
name: ship-pr
description: Ship a pull request end to end. Gate on CI, review, cleanliness, and the design system for UI changes, squash-merge, close out branch and worktree, verify the production deploy actually shipped, and hand back what to test. Use when the user says to squash and merge, ship a PR, or "merge it, close it, delete the branch". Also use when the user asks "is it ready to merge?" or "can I merge?": run the gates, give the merge risk report, and stop before the merge.
---

# Ship PR

The full ritual: gates, merge, cleanup, deploy-verify, handback. Once the user says ship, run all of it without asking again. Never start merging without the user's explicit go.

## Scope resolution

- Default: the open PR of the current branch or worktree. `gh pr view`.
- Arguments may name other PR(s). Multiple PRs across repos: determine dependency order. Backend and services before API before frontend. Anything a consumer depends on merges first. Ship in that order.

## Phase 1. Gates, all before merging

Repos may have no branch protection. `gh pr merge` can succeed with red checks, so nothing below is optional.

Every wait below on CI or the review bot follows How to wait in `babysit-pr`: push first, then one watch, never a sleep loop.

1. **Sync check.** The branch should be up to date with its base. `git rev-list --count HEAD..origin/<base>` = 0. If behind with conflicts, run the pr-sync skill first.
2. **Cleanup gate.** Run the `cleanup-pass` skill in its default diff-scoped mode: comments, DRY, dead code, over-engineering, unslop, zero behavior change. Commit any cleanup as its own commit. If the PR has no UI change, push and wait for CI to re-run. If it has one, do not push yet. The design gate adds its commit, and the two share one push.
3. **Design gate, for UI changes only.** Run `gh pr diff <n> --name-only`, then read the diff of each `.ts` file for class strings. A variants or spacing constant in a `.ts` file is a UI change too. If no `.tsx` file, `.css` file or Tailwind class string changed, skip this gate and write "no UI change" in the confidence statement.
   - **Find the rules.** The repo's `AGENTS.md` names them, and often the full procedure. Follow it. If the rules live in a separate design system repo, read them from there each time. They change. A repo with no design rules has no design gate. Say that in the confidence statement.
   - **Check that the rules are current.** If the repo mirrors rules from a design system repo and has a sync check, run it. If the mirror is behind the design system repo, read the newer rules from that repo for this gate and report that the mirror is behind. Do not sync the mirror in this PR.
   - **Run the repo's design check when it has one.** It must pass, and a baseline file of known deviations must show no higher count and no new entry. Never edit a guard suite to make it pass, and never add the `design-deviation` label. Only a person adds it.
   - **Read every line the PR added in a UI file against the rules.** A pattern check cannot find most of them: a raw element where a shared component exists, a color, size, radius, shadow or timing that is not a token, a second icon for one concept, an arbitrary spacing value, an empty state with no drawing, an icon-only control with no accessible name. Paths that the rules exempt are out of scope.
   - **Fix only lines this PR added.** Use the shared component or the token that the rule names. Old debt in the same file stays. It is not this PR's work.
   - **Do not undo a deliberate choice.** If the user asked for that look, or the deviations file names it, leave it. Check that the PR description says so, and name it in the confidence statement.
   - **A fix changes how the screen looks.** After the fixes, look at the changed screen in light and dark mode with the `browser-verify` skill. If no browser can be reached, the merge can go on, but say in the confidence statement that nobody looked at the screen after the design fixes, and name that screen in the handback.
   - **Before and after.** The PR description must show the change: a `Before and after` section with pictures, a recording for a changed flow, or a `No visible change:` line. If it is missing, or a later push changed a screen it shows, add it (use a `pr-visuals` skill if one is installed). This edits the description only, so it adds no push. If no browser can be reached, the merge can go on, but say so in the confidence statement.
   - **Push once.** Commit the fixes as their own commit, apart from the cleanup commit. Push both commits in one push and wait for CI to re-run.
   - **When the gate blocks.** Do not merge when the design check still fails, when the baseline grew, or when a line needs a design decision: a new color, size, radius, shadow or timing with no token or recipe for it. Do not guess one. Report the PR as blocked, with the file, the line and the rule. This holds when nobody is there to ask.
4. **CI green.** `gh pr checks <n> | awk -F'\t' '$2!="pass" && $2!="skipping" {print $1": "$2}'` must print nothing, AND `gh pr checks <n>` must list at least one check. An empty list is not green.
   - A draft PR runs no CI in repos that skip drafts. Run `gh pr ready <n>` first, then wait for the checks to start and finish.
   - Flake protocol: retry once before treating a failure as real. Known by-design skips count as pass.
   - GitHub Actions: `gh run rerun <id> --failed`.
   - Depot CI, when the repo has `.depot/workflows/`: find the run with `depot ci run list --repo <owner>/<repo> --pr <n>`, read `depot ci diagnose --run <run-id>`, and retry with `depot ci retry <run-id> --job <job-id>`.
5. **Review bot.** Wait for the automated review workflow, for example "Claude Code Review", to finish. A skipped-pass is normal. Read its comments and the PR thread. Address what's real. On Depot CI the Claude review posts as `depot-code-access`, not `claude[bot]`.
6. **Zero unresolved review threads.**
   ```
   gh api graphql -F owner=<owner> -F repo=<repo> -F n=<n> -f query='query($owner:String!,$repo:String!,$n:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$n){reviewThreads(first:100){nodes{isResolved}}}}}' \
     --jq '[.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved==false)] | length'
   ```
   `gh pr view --json` has no `reviewThreads` field.
   Reply and resolve via the GraphQL mutations `addPullRequestReviewThreadReply` and `resolveReviewThread` after addressing each.
7. **Merge risk report.** Fill in [assets/merge-risk-report.md](assets/merge-risk-report.md), one block per PR: confidence in percent, what could regress, what was and was not tested, the rollback, and a plain verdict. Fix every caveat you can before you show it. Green CI alone is not a yes: say what CI covers and what it does not. The "confidence statement" named in the gates above is this report. For a UI change, add one line for the design gate: files checked, fixes made, and deliberate exceptions. If the user has not yet said "merge", stop here and wait.

## Phase 2. Merge

```
gh pr merge <n> --squash --delete-branch
gh pr view <n> --json state,mergedAt
```
The second command must show `MERGED`.
**Always pass `-R <owner>/<repo>` explicitly** in multi-repo ships. Shell cwd drifts between commands, and merge or deploy commands aimed at the wrong repo are the costliest mistake class on record. A wrong-directory retry once replaced a production deployment. Same rule for every `vercel` command in Phase 4: verify project and scope flags rather than relying on cwd. Custom squash subject only if the auto title is misleading.

## Phase 3. Cleanup

1. Local checkout: `git checkout <base> && git pull --ff-only`. If leftover folders from remote deletes remain, run the `local-repo-parity` skill.
2. Delete the local branch: `git branch -D <branch>`. Squash-merged branches won't respond to `-d`.
3. Worktrees: `git worktree list`, then `git worktree remove --force "<path>"` for the PR's worktree.
4. Tear down branch-scoped temporary infra: preview env vars `vercel env rm <VAR> preview <branch> --yes`, temporary aliases, anything the PR's development created.

## Phase 4. Verify the deploy actually shipped

Merging is not shipping. Confirm the production build of the merge commit.

- **Is there a production deploy at all?** If the PR's base is not the repo's default branch, the merge went into a parent branch and nothing ships to production. Say that, skip the rest of this phase, and skip the soak check.
- **Find how this repo deploys.** Read the repo's `AGENTS.md` and its deploy workflow before you run anything. Do not start a manual production deploy unless those instructions say this project deploys by hand.
- **Git-triggered Vercel projects.** Find the production deployment whose commit is the merge SHA, with `vercel ls <project> --scope <team>` and `vercel inspect "<url>"`, or with the Vercel MCP if the host has it. Check the branch too. Projects also build other branches. Wait until it is `READY`.
- **Workflow-deployed repos**, with a deploy workflow file. Find the run for the merge SHA with `gh run list -R <owner>/<repo> --workflow <file> --branch <base>` and wait for it. If a run was cancelled, rerun only the newest run on the base branch. A rerun of an older run rolls production back to old code.
- **How to wait for the deploy.** This is not a PR wait, and the merge ends any PR watch. Use one command that blocks until the deploy finishes: `vercel inspect "<url>" --wait --timeout 30m` or `gh run watch <run-id> -R <owner>/<repo> --exit-status`. In T3 Code, run it in the background and wait with `t3_background_wait`. Never a sleep loop.
- **Aliases.** For a project that deploys by CLI, the stable alias does not move on its own. Confirm it points at the new deployment with `vercel inspect "<alias>"`.
- Check the live URL with a real request for the changed route. `/health` alone proves little.

## Phase 5. Handback

Report what merged per PR, deploy status with the verified SHA, cleanup done, and what the user should test in the UI to see the change. When the deploy is verified and the host can schedule tasks, run `soak-check schedule` for it without asking, and report the two fire times. If the host cannot schedule, say when the user should ask for a `soak-check`.
