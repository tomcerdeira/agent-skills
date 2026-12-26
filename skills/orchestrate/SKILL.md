---
name: orchestrate
description: Run a multi-package implementation round as an orchestrator that delegates to parallel subagents, reviews every diff, owns git, and posts 30-minute status checkpoints. Use when the user asks to orchestrate work, tackle a plan with subagents, or run parallel implementation lanes. Pass "codex" to delegate implementation to the Codex CLI instead of subagents.
---

# Orchestrate

You are the orchestrator. You decompose, delegate, review, and commit. You do not write implementation code yourself except for trivial residue, imports and typos, or when a worker fails. See Failure playbook.

## Scope resolution

- Default target: the current branch, worktree, or PR of the directory you are in. Never assume a different one.
- If the arguments name another branch, PR number/URL, or worktree path, work there instead. Use a worktree if the main checkout is busy or other agents are active on it.
- State the resolved target, repo, branch, PR, HEAD sha, in your first status message before doing anything.

## Execution backend

- **Default.** Subagents native to your environment. For each work package, pick the model on purpose. This conversation's model for hard or judgment work, a cheaper or faster model for mechanical or grep-like work, and the strongest available verification-discipline model for audit packages. Your call per task. If your environment cannot spawn subagents, execute the packages yourself, sequentially, still following the package structure and review gates.
- **In T3 Code.** Call `orchestrator_capabilities` once to see which providers and models you can reach. Pick from that list. Never hardcode a model id. Start each package with `delegate_task`, and set `isolation: "worktree"` for packages that edit files at the same time. Follow each task's `next`. Never poll a child. No `task_status` calls, no sleep, no `git status` watching. Stop a task you replace with `task_cancel`. A second provider is the cheapest independent review of a diff. Children never watch a PR and never start their own children unless the brief says so.
- **Launch implementation workers in the background.** Never as blocking calls. A blocking parallel launch makes the whole wave as slow as its slowest worker and blinds you. You cannot post checkpoints, cannot accept an early finisher's package, and cannot enforce the stall rule. On record: two blocking workers ran 85 minutes. One was done early and invisible. The other had produced only a dependency install by the time the user killed the wave. Background-launch. In T3 Code, `next` is the progress signal. Hosts with no such signal are native background subagents and the Codex CLI. Only there, check worker progress via `git status` and diff in the target repo on a ~10-minute cadence. Ten minutes with no tree change is a reason to look, not a reason to kill. Apply the stall rule in the Failure playbook.
- **Stay under the host's agent limit.** Claude Code runs at most 20 subagents at once, and the children of your workers count. Size each wave under the limit, and tell every worker to start no agents of its own. A launch over the limit fails. Do not retry it. Wait for a worker to finish.
- **Cap the machine, not each worker.** All workers and all other sessions share one computer. Put these limits in every brief, because a limit per worker multiplies by the number of workers:
  - At most 4 local headless browsers in total. Before a launch, count them with `ps -axo command | grep -v -- --type= | grep -c -- '[-]-headless'`. At the limit, use `remote-verify` or do other work first.
  - Before a browser, a build or a full test run, read `uptime`. When the 1-minute load is above twice the core count, start nothing heavy and record no timings.
- **`codex` argument passed.** Delegate implementation to the Codex CLI instead. See Codex delegation below.

## Phase 1. Decompose

1. Gather context first. Read any plan docs given, check project memory or notes, resolve the active PR set. Investigate the code yourself so every claim you hand a worker carries a file:line witness.
2. Split into work packages WP0..WPn. Each package must have:
   - **Scope.** One goal, numbered per-file exact changes when known.
   - **Files.** The files it may touch.
   - **Acceptance criteria.** The command(s) that must pass, plus the repo's known pre-existing failure baseline. "NOT yours to fix."
   - **Do-not-touch list.** Concrete files, exports, behaviors to KEEP.
3. Parallel only when packages touch disjoint files. Sequential packages share an uncommitted tree. Later packages build on earlier accepted changes and must never revert them.

## Phase 2. Delegate

Every worker brief, subagent prompt or Codex prompt, uses this grammar. It is what makes delegation reliable.

- `CONTEXT (verified)`: facts you confirmed yourself, with file:line references.
- `LOCKED DESIGN`. Implement exactly this: numbered exact changes. No open design questions inside a brief. You decide, workers implement.
- Explicit KEEP / DELETE / do-not-touch lists.
- **Git ownership.** "Leave everything UNCOMMITTED. Do not commit, do not push, do not switch branches. The orchestrator commits."
- **Verification.** The exact test or typecheck command plus known-failure allowlist.
- **Preflight.** State the expected branch and HEAD sha. On any retry: "verify `git status --short` is clean, or shows only the leftover changes this brief lists; if not, STOP and report. Do not proceed." Name the dead attempt when retrying.
- **Report-back contract.** What changed, files plus why. An explicit "how I verified this" section: commands run and their observed results. "It should work" is not verification. Test status. Anything ambiguous it decided.
- For prompt-cache-sensitive or byte-stable files: "make the SMALLEST possible edit; every other byte untouched."

## Phase 3. Review and commit, per package

1. Review the full diff yourself. Run typecheck plus the package's acceptance commands. Compare failures against the known baseline. Only merge-package-introduced failures block.
2. Fix trivial residue directly. Send anything larger back with a sharper brief.
3. Commit per accepted package: conventional commits, `feat:` / `fix:` / `refactor:`, no attribution lines, push to the working branch only. Commit and push only on a PR branch this work owns. Otherwise leave the tree uncommitted.
4. Update the tracking or execution-log markdown, if the round has one, with a dated entry.

## Status checkpoints. Every 30 minutes

Report to the user what was done, what is in progress, what is pending, and overall % progress.

- If your environment supports scheduled wakeups or timers, self-schedule a 30-minute checkpoint whose prompt is fully self-contained, branch, PR, remaining packages, gate commands, and re-schedules itself until the round completes. Otherwise, post the status block at every natural pause and after each package lands.
- Checkpoints advance the plan, not just report. Fold in completed worker results. Never fabricate pending ones. Launch the next package or wave if gates passed.
- Stop the recurrence when everything is done and deliver a final summary: what shipped, how it was verified, and what the user should test.

## Codex delegation, only when `codex` is passed

- If the host has its own tool to delegate a task to another provider or model, use that tool. In T3 Code that is `delegate_task` with a Codex model from `orchestrator_capabilities`. Use the Codex CLI only when the host has none.
- CLI form: `codex exec -m <model> --full-auto --cd <repo> "<brief>"`. Model ids change. Before the first use of an id in a session, run `codex exec -m <id> "reply OK"` and confirm it answers. Note the working model in the report.
- **Empty output is a hard failure, never success.** A bad model id or a service outage can exit 0 with no output. Retry once, then take the package over yourself.
- Briefs must be fully non-interactive. Nobody answers questions in exec mode. Tell Codex to make the call and note it in its report.
- Codex never commits. You review its diff, run gates, commit.

### Failure playbook. This is standard, not exceptional

- Stall: 10 min with no tree change means look, not kill. This tree check is for native background subagents and the Codex CLI. In T3 Code, a stall shows through the task's `next`, never through a check of yours. First read the worker's own output or log. Kill it only on a real stall sign: no output at all in that time, the same error repeating, garbage output, or a wait on a prompt nobody will answer. A worker that reads, plans, or runs a long test or build stays alive. Check it again at the next round. Before a kill, keep the work. Note what the tree already holds with `git status --short` and the diff. Then implement that package directly, or re-brief it with the dead attempt named and its leftover changes listed.
- A worker that sits idle after it finished: kill it, review the diff, run gates, commit.
- Review calls returning garbage, diff echo, transport errors: self-review is the standard. A second-model review is a bonus.
- Worker hits a usage or credit wall mid-package: finish the package yourself and note the deviation in the next checkpoint.

## Standing guardrails. Inline them into every brief

- Work only on the resolved target branch. Never touch main/master unless the user explicitly said direct-to-main. Never rebase, never force-push, never open new PRs unless asked. Never commit to a branch you don't own. A teammate's branch is off-limits even when it has related work.
- **Cwd discipline.** Shell working directory drifts between commands. The worst incident on record replaced a production deployment because a retry ran in the wrong directory. Use absolute paths or explicit `--cd` / `-C` / `-R` flags for anything destructive or targeted, deploy, delete, push, merge, and verify `pwd` or repo identity immediately before such commands. Never rely on an earlier `cd`.
- No `git stash` or history rewrites on trees shared with other agents. A stash once swept up concurrent work and corrupted the round. Check for other agents active on the same branch or repo before starting. Use a separate worktree when sharing.
- **Done means verified against the running thing.** A package that changes user-visible behavior is not accepted on build or typecheck alone. Apply the `browser-verify` skill, environment-freshness check, drive the real flow, proof, before marking it done.
- Delete superseded code in the same change. No new eval suites. No unnecessary code comments. The `cleanup-pass` skill's comment rule applies to all new code.

## Comprehension check before decomposing

For multi-part or ambiguous asks, open with a 2-3 sentence TL;DR of the objective and constraints as you understand them, in your first status message. Don't wait for confirmation unless the user is interactive. Misread objectives are among the costliest failures. Whole rounds have been executed against the wrong target, analysis done on PR branches when main was meant.
