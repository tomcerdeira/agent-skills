# Changelog

## 2026-12-19

From a review of one month of real sessions. Owner's decision to build all six.

- `start-work`: new `scripts/prepare-branch` with `plan` and `create`. It replaces the retyped default-branch, collision and worktree recipes, prints JSON with a verdict, renames to `-2` or `-3` after old PRs, and refuses to create if the base moved. Step 4 gives the `ALLOW_NO_VERIFY=1` form for the empty first push.
- `preview`: new `scripts/preview-check <owner/repo> <pr> [<url>]`. It is read-only, prints a verdict for the PR head's deployments, and says whether a given link runs the head commit.
- PR waits follow one rule in `babysit-pr`: push first, then one `watch_pull_request` in T3 Code or one blocking `gh pr checks --watch` elsewhere, never a sleep loop. `ship-pr` and `pr-sync` point to it. A deploy wait is a separate single wait.
- `soak-check`, `preview`: a log call that the retention limit rejects is not repeated.
- Shell examples in `start-work`, `preview`, `ship-pr` and `pr-sync` quote their arguments and carry no trailing comments.
- Hooks: the post-edit rules now fire in Codex. Codex sends the `apply_patch` text in `tool_input.command`, which the guard did not read. Each file of a patch is checked under its own path.
- Hooks: `code-comment` is advisory. Alone, it exits 0 and sends a note through `additionalContext`. Stronger rules still exit 2.
- `scripts/validate` skips the `.git` file of a linked worktree.

## 2026-12-15

- New skill `catch-up`: reopens an old thread, checks live state, then drops the work or brings it up to date with `pr-sync`. Written fresh from an MIT-licensed public skill of the same name. Force-push and comments on a teammate's PR still need the owner's go.

## 2026-12-04

- `browser-verify`: wait for a condition with `agent-browser wait`, not with `sleep`. Evidence: 2,341 shell calls slept before a browser command in 135 days, 1,481 of them in the last full month.
- `orchestrate`: states the limit of 20 concurrent subagents. Evidence: 119 launches failed on it.
- Guard: `prod-deploy` lets `vercel ls`, `list`, `inspect`, `logs` and `metrics` pass with `--prod`. Evidence: 96 of 135 blocks were these read-only commands.

## 2026-11-27

- First version. Twelve skills, the core principles, the guard hook with tests, three workflows, the installer and the validator.
- Added fifteen workflow skills from the owner's team catalog, with company details and the Claude-only `argument-hint` key removed. Two skills they mention (`pr-visuals`, `inspect-agent-run`) are not included.
- Guard: new rules `pr-not-draft` (on), `prose-dash` (on) and `code-comment` (off by default).
- New skill `house-code-style`: feature layout, thin routes, exported service instance, no barrels, naming, typed errors. The layout section of the refactor review file now points to it.
- Removed `prove-it-works`, `ship-readiness`, `delegation-briefs` and `spec-before-build`. They overlapped with `browser-verify`, `soak-check`, `ship-pr`, `babysit-pr`, `handoff`, `orchestrate` and `explore-report`. The plan template and plan review moved into `explore-report`. The merge risk report moved into `ship-pr` and the close-out checklist into `handoff`. Not carried over: the production cutover runbook, and the sub-agent brief and unattended-run rules. They stay in git history.
- Added a GitHub workflow that runs `scripts/validate` on each push.
- Test policy settled by the owner: few tests or none; throwaway tests are not committed. Moved from open questions to a rule in `principles/core.md`.
- `explore-report`: also writes `report.html`, a light one-page view of the findings with a plain-words TL;DR and inline SVG diagrams.
- Evidence window: 2024-08 to 2026-11-27. See `docs/research-methodology.md`.
