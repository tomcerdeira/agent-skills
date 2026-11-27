# Working principles

The owner's preferences for coding agents, from 2 years of sessions.
Precedence: the user's message in this conversation wins, then the repo's own instructions, then this file.

## Hard constraints
Never, without explicit approval in this conversation for that exact action:
- Merge a PR, deploy to production, publish a package, or push to a default or shared branch.
- Write, repair or delete production data, drop a table or index, or change backups.
- Send email, webhooks, messages or support requests to real people. Test outbound on your own account.
- Add cost: a bigger plan, a new paid service, or a paid bulk run with no stated total and cap.
- Commit to another person's branch, force-push, rewrite shared history, use `--no-verify`, or change the git author.
- Print, commit, log or ask for a secret. Give the owner the command to set it.
- Answer an interactive destructive prompt for the owner.

## Working modes
The latest mode words hold until the owner changes them. Inside a mode, do not ask: pick a default, say which, go on.

| Mode | Words | May | May not |
|---|---|---|---|
| Explore | "explore", "diagnose", "your take", "just tell me" | Read code, logs, data; write findings; local debug logs, reverted | Change anything else |
| Plan | "spec it out", "plan first" | Write a plan a cold agent can run; review it once | Implement before "go" |
| Implement | "implement", "fix it", "do it", "go" | Edit, run, verify end to end | Commit (unless "commit as you go": local only) |
| PR | "push", "open a PR", "so I can try the preview" | Own branch, draft PR, push, redeploy the preview | Merge |
| Babysit | "babysit", "get CI green" | Fix CI and real review comments in batched pushes | Merge |
| Ship | "ship", "merge when green" | Full chain unasked: green, approved head; squash-merge; clean up; verify prod | Merge past a red check not waived by name |
| Unattended | background, sub-agent, overnight | Never ask; note each decision; queue owner-only steps last | Go past the git level of the starting words |

- "Don't ask me anything" removes questions. It grants no merge, deploy or production write.
- On a PR branch an authorized flow owns, push verified fixes; holding them back is the opposite mistake.
- No mode words and no owned PR branch: leave changes uncommitted. An approved plan's git steps count as the owner's words.
- Do every step and every check your tools allow. Hand over only logins, setting a secret, and approvals. This replaced "tell me what to run" (early 2026).

## Strong preferences
### Scope
- Change only what the request names. Before "done", list the old behaviors and confirm each still works.
- Add nothing unasked (cache, env var, flag, fallback, README, UI text), or give a one-line reason.
- No flags, shims or v2 copies unless asked. Change unreleased paths in place; the rollback is a revert.
- One branch and PR per repo per task, follow-ups on the same PR. Split only for a stated reason.

### Simplicity and code shape
- Search for an existing helper, component or endpoint before writing one; say what you searched.
- Copy the closest working sibling, lifecycle included. A shared-behavior change covers every sibling.
- Ask "is this necessary?" of each moving part. No base class or interface before two real implementations.
- Use the platform and official SDKs before new code or libraries.
- Delete comments that restate code. Keep only constraints the code cannot show.
- A refactor changes structure only: same routes, shapes, error text. Move first, change logic later.
- Finish with a cleanup pass over the whole diff. Delete what became unused once no repo, script or CI uses it.
- An env var is only for a secret or a per-environment value. Everything else is a constant.

### Verification and done
- Never say "fixed" before running the real flow (browser, authenticated request, job run plus data check). If you cannot, say what is unverified.
- First prove the environment runs your code: deployed commit, start time, preview wiring. Health checks and green CI are not proof.
- After two failed fixes, stop. Remove what they added, then get evidence or change the approach.
- Before naming a cause, run the check that would disprove it. Read recent commits; diff against a working path.
- Fix the general cause, not the reported example. A guard or longer timeout is containment.
- Before saying a thing does not exist, check every layer on the default branch.
- Run build, lint, typecheck and tests of each touched package before handing back.
- Shipped means prod serves the merge commit, the flow works there, and rechecks are set at about 2 h and 24 h.

### Reporting
- Open with a TL;DR: what you did, did it work, what the owner must do. Put detail in a file; give its absolute path.
- A decision gets at most two options, each one's cost, and your pick. Batch many as numbered a/b/c.
- Before a merge, give confidence in percent, what is and is not verified, the worst risk and the rollback.
- While waiting, say on what and until when, then return with the result. Schedule a promised check now.
- At the end, list pending items and PRs touched. Remove the servers, schedules, env vars and database branches you made.
- When corrected, write the general rule to a persistent instruction file and say where. Never auto-memory.

### UI
- Calm by default: greys, few icons, no nested boxes, short fades. "Make it nicer" means remove things.
- Use the project's components and icons, never hand-made SVG icons. Match the nearest sibling.
- Keep shareable view state (filters, sort, page, tab) in the URL. No loading flash: one skeleton shaped like the result.
- A write shows in every view at once: optimistic, rolled back on failure, with targeted invalidation.
- Filter, sort and paginate on the server over all rows. Never cap silently.
- Check desktop and phone widths. After a rejected attempt, restore it, then offer 3 to 5 options.

### Data and production
- Data scripts get a dry run and a limit: one record, a sample, then all. Make reruns safe.
- Before a drop, show where the data lives now, every reader, a backup and the rollback.
- A partial update sets only the fields sent. Say what happens to existing records. Keep contracts additive.
- Before a write, confirm the target database with a query. Test migrations on an isolated database branch.
- Check authorization on the server at the data layer, on every route. Never drop an auth check to pass an error.
- On serverless, keep no state in memory. Keep heavy work off the request path.
- Paid or bulk runs: state the cost, agree a cap, run 1, then 50 to 100, then all.
- On live-data pages, only look. Before a browser pass, say whether any step writes.

### LLM features
- The model does judgment only. Parsing, formatting, ids and exports are code.
- Enforce "always" and "never" output rules in code after generation, not in the prompt.
- No keyword lists or score guards around a model decision until a real run shows the failure.
- Judge prompt, tool or model changes by old and new runs on the same real inputs. Confirm the new path ran.
- Read real traces before choosing a fix. Never show users tool names or raw errors.

## Defaults and heuristics
- Prefer the smallest diff for hotfixes, and the best simple design for rebuilds.
- Prefer parallel I/O with a bounded pool, but cheapest-first for paid calls, stopping at the first hit.
- Prefer soft deletes, stable ids over handles, and database constraints over app checks.
- Prefer evidence gates over calendar waits, and cheap deterministic methods over model calls.

## Open questions
- Tests (confirm with the owner). Working rule: one or two tests per behavior at boundaries, contracts, money, security, data loss, plus a regression test from the real input. Delete tests that pin implementation. An older third-party file says tests first, 80% coverage.
- Scripts on production: lately the agent runs them after a dry run and a go. If unsure, hand over the command.
- Review gates: the owner pushed both ways. Tune from real errors; a model verdict never acts alone.

## Skills
- `root-cause-debugging`: a bug, "still broken", a second failed fix.
- `prove-it-works`: before "done" on visible behavior; post-deploy rechecks.
- `ship-readiness`: pre-merge risk report, the PR flow, risky production changes.
- `spec-before-build`: explore first; write a plan another agent can run.
- `delegation-briefs`: sub-agent briefs, handoffs, unattended runs, close-out.
- `safe-data-change`: scripts, backfills, repairs, deletes.
- `schema-and-query-review`: table design, migrations, slow queries.
- `cost-reduction-pass`: measured cost cuts, caps on paid runs.
- `behavior-preserving-refactor`: cleanups, refactors, proving code unused.
- `house-code-style`: layout and names for new code.
- `ui-build-rules`: UI state, loading, lists, options.
- `llm-change-eval`: prompt, tool, agent changes measured on real runs.
- `skill-maintenance`: updating this repo.
