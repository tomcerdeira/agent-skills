# Changelog

## 2026-12-26

- `soak-check`: new `scripts/vercel-logs`, a read-only reader for all request logs in a window. `vercel logs` returns 50 rows per call, so agents wrote their own slow pagers again and again. From an audit of tool call times.

From an audit of 90 days of sessions for compute use.

- `orchestrate`: a cap for the whole machine on local headless browsers, and a load check before heavy work. Limits per worker had multiplied by the number of workers. The cap of 4 is an estimate.
- `browser-verify`: close each browser and dev server you started. Orphans were found running.
- `start-work`, `pr-sync`: do not run a check by hand when the pre-push hook runs the same check.

## 2026-12-21

- `core`: the test rule beats a plugin or hook that asks for a test. Owner's decision after an audit for Claude Opus 5.6.
- `unslop`: an output style or a voice the user asked for wins over "Adding soul". The pattern list still applies. Same audit.
- `evals/run.py`: the default grader is `claude-opus-5-6`.
- New skill `remote-verify`: `browser-verify` with the browser on the owner's own always-on Linux machine, reached over SSH as `verify-box`. One check at a time, with a lock. Ships the tested Chrome start script in `scripts/agent-chrome.sh`. Owner's request.

## 2026-12-19

- `core`: the `--no-verify` rule names its one exception, the empty first push in `start-work`. Owner's decision after a prompt audit.
- `preview`: a missing value is fetched by CLI or MCP first. The agent never asks for a secret. Owner's decision.
- `cleanup-pass`, `orchestrate`: commit and push only on a PR branch the work owns. Owner's decision.
- `AGENTS.md`: the name rule covers the owner's companies, customers and people. Vendor tool names are fine. Owner's decision.
- Test policy applied where older text still ordered tests: `root-cause-debugging` step 10 and its done list, the plan template in `explore-report`, the `investigate-fix-ship` workflow, the README, and the coverage line in `behavior-preserving-refactor`.
- Removed lines that describe an older rule from `core`, `root-cause-debugging`, `ui-build-rules`, `llm-change-eval` and `safe-data-change`. `skill-maintenance` step 8 now records what a rule replaced in `docs/principles-evidence.md`.
- `browser-verify`: the rule about the logged-in profile names the profile.
- `read-ticket`: Astra at medium effort stays the preferred reader, and the session takes its id from the models the host lists. When no Astra route can read the ticket, the parent reads it with its own Linear tools and says so in the first TL;DR. It reports a blocker only when no model in the session can reach Linear. From a prompt audit.
- `orchestrate`: in T3 Code the orchestrator follows each task's `next` and never polls a child. The 10-minute `git status` check covers only native background subagents and the Codex CLI. Ten minutes with no tree change means read the worker's output first. A kill needs a real stall sign, and the tree's state is noted before it. A retry brief lists the leftover changes, and preflight accepts only those. From a prompt audit.
- Test policy applied to more lines that ordered a test: `schema-and-query-review` (the clip rule, the API proof in its done list, the query equivalence step), `house-code-style` section 7, and `behavior-preserving-refactor` step 3, where characterization tests are now throwaway.
- `scripts/validate` skips the `.git` file of a linked worktree. It holds an absolute path, so validate failed there.

From a review of one month of real sessions. Owner's decision to build all six.

- `start-work`: new `scripts/prepare-branch` with `plan` and `create`. It replaces the retyped default-branch, collision and worktree recipes, prints JSON with a verdict, renames to `-2` or `-3` after old PRs, and refuses to create if the base moved. Step 4 gives the `ALLOW_NO_VERIFY=1` form for the empty first push.
- `preview`: new `scripts/preview-check <owner/repo> <pr> [<url>]`. It is read-only, prints a verdict for the PR head's deployments, and says whether a given link runs the head commit.
- PR waits follow one rule in `babysit-pr`: push first, then one `watch_pull_request` in T3 Code or one blocking `gh pr checks --watch` elsewhere, never a sleep loop. `ship-pr` and `pr-sync` point to it. A deploy wait is a separate single wait.
- `soak-check`, `preview`: a log call that the retention limit rejects is not repeated.
- Shell examples in `start-work`, `preview`, `ship-pr` and `pr-sync` quote their arguments and carry no trailing comments.
- Hooks: the post-edit rules now fire in Codex. Codex sends the `apply_patch` text in `tool_input.command`, which the guard did not read. Each file of a patch is checked under its own path.
- Hooks README: the Codex results are from a live run with the hook installed and trusted.
- Hooks: `code-comment` is advisory. Alone, it exits 0 and sends a note through `additionalContext`. Stronger rules still exit 2.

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
