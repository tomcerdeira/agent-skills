# agent-skills

Personal skills, principles, hooks and workflows for coding agents. Everything here was distilled from the owner's own work history: what the owner told agents, corrected, rejected and repeated over about two years.

It works with Claude Code and Codex. The skills follow the open Agent Skills format, so other harnesses that read `SKILL.md` folders can use them too.

## Quick start

1. Clone the repo into a folder you will keep: `git clone <repo-url> agent-skills`, then `cd agent-skills`. The installer links to this folder, so deleting it breaks every skill.
2. Run `scripts/install` with no flags. It is a dry run. It lists the links it would make and changes nothing.
3. Run `scripts/install --apply` to link the skills. The principles and the hook are opt-in. See [Install](#install).
4. Start a new agent session and ask for real work. A skill loads when the request matches its description. Some requests and the skill each should load:

| You say | Skill that should load |
|---|---|
| "The CSV export worked last week. Now it downloads an empty file. Fix it." | `root-cause-debugging` |
| "The legacy_sessions table looks unused. Drop it." | `safe-data-change` |
| "Explore how we could add team workspaces. Don't implement yet." | `explore-report` |
| "I have to stop for today. Write a handoff." | `handoff` |
| "Update my skills from what I corrected in the last three weeks." | `skill-maintenance` |

To read before you install, start with `principles/core.md`. It is about 120 lines and sets the rules every skill assumes. Then open the `SKILL.md` of a skill you would use this week.

Some workflow skills assume pull requests, CI and preview deploys.

## What is in it

| Folder | What | Loaded |
|---|---|---|
| `principles/core.md` | The short always-on layer: hard limits, working modes, strong preferences, open questions | Every session, if you opt in |
| `skills/` | Ten task skills plus fifteen workflow skills, each a `SKILL.md` with optional `references/` and `scripts/` | Only when a task matches the description |
| `hooks/` | One standard-library Python guard with pre-action and post-action checks, and its tests | Only if you add it to your harness config |
| `workflows/` | Three short chains that say which skills to use in which order | When you ask for one |
| `evals/` | Test cases, a runner and the last measured results | Never; for maintainers |
| `docs/` | Compatibility, method, knowledge map, evidence for each principle | Never; for maintainers |
| `scripts/` | `install` and `validate` | You run them |

## Skills

| Skill | Use it for |
|---|---|
| `root-cause-debugging` | A bug, "still broken", a second failed fix |
| `safe-data-change` | Scripts, backfills, repairs, deletes on real data |
| `schema-and-query-review` | Table design, migrations, slow queries |
| `cost-reduction-pass` | Measured cost cuts, caps on paid runs |
| `behavior-preserving-refactor` | Cleanups and refactors, proving code unused |
| `ui-build-rules` | UI state, loading, lists, design options |
| `llm-change-eval` | Prompt, tool and agent changes measured on real runs |
| `house-code-style` | Layout, naming and errors for new projects, services and features |
| `skill-maintenance` | Updating this repo from new evidence |
| `catch-up` | Reopen an old thread: drop the work or bring it up to date |
| `remote-verify` | `browser-verify` on the owner's own Linux machine over SSH |

### Workflow skills from the team catalog

The owner wrote these for a team skills repo and uses them daily. They were copied here on 2026-11-27 with company names, addresses and setup details removed. On 2026-11-27 they replaced four overlapping skills of this repo (`prove-it-works`, `ship-readiness`, `spec-before-build`, `delegation-briefs`), and `explore-report` took over the plan steps of `spec-before-build`.

| Skill | Use it for |
|---|---|
| `start-work` | New branch, worktree and draft PR, then the work |
| `babysit-and-ship-pr` | One PR from sync to merge and deploy check |
| `ship-pr` | Gates, squash-merge, close-out, production check |
| `cleanup-pass` | Comments, dead code, duplication, with no behavior change |
| `browser-verify` | Drive the real flow in a logged-in browser |
| `soak-check` | Production health some hours after a deploy |
| `orchestrate` | Parallel implementation lanes with one owner of git |
| `pr-sync` | Bring a PR branch up to date with its parent |
| `unslop` | Cut AI tells from writing |
| `babysit-pr` | Draft to merge-ready: CI green, review approved |
| `read-ticket` | Read and clarify a ticket before work |
| `explore-report` | Read-only investigation with a ranked report |
| `handoff` | Write or continue from a handoff document |
| `local-repo-parity` | Make a local clone match its remote |
| `preview` | A working preview link, wired and proven |

## How the skills connect

These diagrams show which skill runs which, and where the always-on rules and the hooks act. An arrow goes from the skill whose text says it to the skill it names.

### The layers

A project's own instructions and skills come first, `principles/core.md` loads every session, and a skill loads only when its description matches. Hooks never call a skill; they check shell commands before they run and file edits after.

```mermaid
flowchart TD
  repo["Project instructions and skills"]
  core["principles/core.md"]
  workflows["workflows/"]
  skills["skills/*/SKILL.md"]
  agent["Agent"]
  tools["Shell commands and file edits"]
  hooks["hooks/ guard, opt-in"]
  repo -->|"first"| agent
  core -->|"every session"| agent
  core -->|"names"| skills
  workflows -->|"orders"| skills
  skills -->|"on match"| agent
  agent --> tools
  hooks -->|"checks"| tools
```

### The pull request flow

`start-work` opens the branch and the draft PR. `babysit-and-ship-pr` then runs four skills in order, and `ship-pr` closes out with a soak check on production.

```mermaid
flowchart TD
  start_work["start-work"]
  bas["babysit-and-ship-pr"]
  pr_sync["pr-sync"]
  cleanup_pass["cleanup-pass"]
  babysit_pr["babysit-pr"]
  ship_pr["ship-pr"]
  preview["preview"]
  browser_verify["browser-verify"]
  local_repo_parity["local-repo-parity"]
  soak_check["soak-check"]
  start_work --> preview
  start_work --> browser_verify
  start_work -->|"then"| bas
  bas -->|"1"| pr_sync
  bas -->|"2"| cleanup_pass
  bas -->|"3"| babysit_pr
  bas -->|"4"| ship_pr
  babysit_pr --> pr_sync
  babysit_pr -->|"on go"| ship_pr
  ship_pr --> pr_sync
  ship_pr --> browser_verify
  ship_pr --> local_repo_parity
  ship_pr -->|"after deploy"| soak_check
  preview --> browser_verify
  local_repo_parity --> pr_sync
  catch_up["catch-up"] -->|"on continue"| pr_sync
  remote_verify["remote-verify"] -->|"proof rules"| browser_verify
```

The next diagram shows which skills run `cleanup-pass`.

### Cleanup and writing

`ship-pr` and `babysit-and-ship-pr` run `cleanup-pass` as a gate, and `babysit-pr` runs it when a review asks. It sends prose to `unslop`, starts a whole-repo round with `explore-report`, and splits a multi-repo round with `orchestrate`.

```mermaid
flowchart LR
  pr_skills["ship-pr, babysit-pr, babysit-and-ship-pr"]
  cleanup_pass["cleanup-pass"]
  unslop["unslop"]
  explore_report["explore-report"]
  orchestrate["orchestrate"]
  browser_verify["browser-verify"]
  pr_skills --> cleanup_pass
  cleanup_pass -->|"prose"| unslop
  cleanup_pass -->|"repo mode"| explore_report
  cleanup_pass -->|"many repos"| orchestrate
  orchestrate -->|"comment rule"| cleanup_pass
  orchestrate -->|"done gate"| browser_verify
```

### Investigation, data and quality

These skills mostly point at each other to split the work, so most arrows here are dotted. A solid arrow means the skill runs the other one as its next step. A dotted arrow means the skill says to use the other one for that part of the job.

```mermaid
flowchart TD
  rcd["root-cause-debugging"]
  sqr["schema-and-query-review"]
  sdc["safe-data-change"]
  cost["cost-reduction-pass"]
  llm["llm-change-eval"]
  bpr["behavior-preserving-refactor"]
  hcs["house-code-style"]
  ui["ui-build-rules"]
  bv["browser-verify"]
  rcd -->|"then"| bv
  ui -->|"then"| bv
  sqr -->|"hands off"| sdc
  sdc -.-> sqr
  sdc -.-> rcd
  sqr -.-> rcd
  bpr -.-> rcd
  hcs -.-> bpr
  rcd -.-> llm
  llm -.-> bv
  llm <-.-> cost
  cost -.-> sdc
```

### Skills that stand alone

- `read-ticket` reads a ticket and agrees the scope with the owner. It names no other skill.
- `handoff` writes a note for a fresh agent, or picks one up. It names no other skill.
- `skill-maintenance` updates this repo from new evidence. Only the owner starts it.

## How a conversation usually goes

The owner's words pick a mode, and the mode decides how far the agent may go in git. Skills load when the request matches their trigger phrases. Inside a mode the agent does not ask. It picks a default, says which, and goes on. The modes come from the table in [principles/core.md](principles/core.md).

```mermaid
flowchart LR
  explore["Explore"] -->|"spec it out"| plan["Plan"]
  plan -->|"go"| implement["Implement"]
  explore -->|"fix it"| implement
  implement -->|"push, open a PR"| pr["PR"]
  pr -->|"babysit"| babysit["Babysit"]
  babysit -->|"ship"| ship["Ship"]
  pr -->|"merge when green"| ship
```

The owner can start at any rung. "Fix it" in the first message skips Explore. A background or sub-agent run is Unattended. That is not a rung. It never asks, notes each decision, and never goes past the git level of the words it started with. A few actions sit above the whole ladder and need the owner's explicit approval in any mode: a merge, a production deploy, a production data write, a message to real people, and new cost.

| Mode | Skills it tends to use | Stops before |
|---|---|---|
| Explore | `explore-report`, `read-ticket`, the diagnose steps of `root-cause-debugging`, the read-only steps of `cost-reduction-pass` | Any change |
| Plan | `explore-report` in plan mode | Building, until "go" |
| Implement | `root-cause-debugging`, `ui-build-rules`, `house-code-style`, `behavior-preserving-refactor`, `schema-and-query-review`, `safe-data-change`, `llm-change-eval`, `browser-verify` | A commit |
| PR | `start-work`, `preview`, `pr-sync` | A merge |
| Babysit | `babysit-pr`, `pr-sync`, `cleanup-pass` | A merge |
| Ship | `ship-pr` or `babysit-and-ship-pr`, then `soak-check` and `local-repo-parity` | A red check nobody waived by name |

`handoff`, `orchestrate` and `unslop` work in every mode.

### A bug report

The owner writes "it worked before, fix it" and gives the failing URL or record. Full stages are in [workflows/investigate-fix-ship.md](workflows/investigate-fix-ship.md).

1. `root-cause-debugging` pulls the real failing input, proves which commit the environment runs, and tests one hypothesis with a check that could prove it wrong.
2. If the owner only asked "why is this failing", the agent stops here with the cause and the evidence.
3. The same skill fixes the whole class of bug and shows the real input failing before and passing after. After two failed fixes it removes them and gets new evidence.
4. `browser-verify` drives the owner's failing case locally, or on the preview once the owner has said "push".
5. The changes stay uncommitted until the owner says "push" or "open a PR".
6. "Ship" lets `ship-pr` run its gates, show the merge risk report, merge, and confirm production serves the merge commit.
7. `ship-pr` schedules `soak-check` for 2 and 24 hours after the deploy.

### A feature from a ticket

The owner pastes a ticket link. Full stages are in [workflows/explore-spec-build.md](workflows/explore-spec-build.md).

```mermaid
sequenceDiagram
  participant owner as Owner
  participant agent as Agent
  owner->>agent: Ticket link
  agent->>owner: read-ticket summary and open questions
  owner->>agent: Answers, then "spec it out"
  agent->>owner: explore-report findings, plan file, numbered questions with picks
  owner->>agent: "1a 2b, go"
  Note over agent: start-work opens a branch, worktree and draft PR per repo
  Note over agent: ui-build-rules or house-code-style while building
  Note over agent: preview wires the backend, browser-verify drives the flow
  agent->>owner: PR and preview links, PRs still drafts
  owner->>agent: "Get it through CI and review and ship it once ready"
  Note over agent: babysit-and-ship-pr runs pr-sync, cleanup-pass, babysit-pr, ship-pr
  agent->>owner: Merged, deploy verified, soak checks scheduled
```

"Go" reaches a draft PR because the git steps of an approved plan count as the owner's words. When phases can run side by side, `orchestrate` hands each one to a sub-agent and keeps git to itself. If the build shows the plan was wrong, the agent stops and fixes the plan file first.

### A data fix

The owner says "fix the bad rows" or "backfill this". `safe-data-change` runs the whole flow.

1. It sizes the job and confirms the target database with a query through the same runtime that will write.
2. For a risky change, it tests on a disposable copy of the database, never on a shared one.
3. The dry run shows matched, unmatched, skipped and needs-update counts. The owner reads them and says go.
4. It writes one record and checks it, then a small sample, then everything.
5. The counts must add up to the input size, and a second run must write nothing.
6. It fixes the write path that made the bad rows. If nobody knows why the rows went bad, `root-cause-debugging` comes first.

A drop or hard delete needs written proof first: where the data lives now, who reads it, a backup, and the rollback.

### A cleanup or cost pass

The owner says "clean up this module" or "cut the bill". Full stages are in [workflows/audit-prioritize-remediate.md](workflows/audit-prioritize-remediate.md).

1. A read-only audit with `explore-report`, `cost-reduction-pass` or `schema-and-query-review` saves findings with evidence and a measured size.
2. The agent ranks them by payoff against the owner's goal, in dollars per month for cost work.
3. The owner picks which items to do.
4. Each item ships as its own change through `behavior-preserving-refactor`, `safe-data-change` or `cost-reduction-pass`, then `ship-pr`.
5. A cost cut counts as saved only once the bill shows it. The agent schedules that check for the day the bill catches up.

### A prompt, tool or model change

The owner asks "is this better?" or "why is the agent slow?". `llm-change-eval` runs it.

1. It writes the goal as numbers and records today's values as the baseline.
2. It reads real production runs and groups failed tool calls by cause.
3. It fixes broken tools first, then tool descriptions, then the prompt.
4. It builds a fixed set of about 10 real inputs plus every failing one.
5. It states what one eval round costs. A paid run with no stated total waits for the owner's approval.
6. It runs old and new on the same inputs, checks that the new path really ran, and compares whole runs.
7. Rollout goes in stages behind a tested kill switch. The owner agrees how long to wait before the old path is deleted.

### Ending or passing on a session

"Wrap up" or "anything left?" starts the close-out in `handoff`. The agent lists pending items and marks the ones that need the owner, lists every PR it touched with its state, and stops every server, schedule, preview and worktree it started. It shows the command that proves each one is gone.

"Write a handoff" saves a document outside the repo for a fresh agent. The next session starts with `read <path> and continue from it`. That agent first checks that branch heads and PR states still match the document.

### Under every flow

- `unslop` applies to all prose the agent writes: chat replies, reports, PR descriptions and handoffs.
- The hooks in [hooks/README.md](hooks/README.md) run under every flow once installed. They block force pushes, skipped git hooks, production deploys and data drops, and flag secrets, skipped tests and new dependencies in edits. An override needs the owner's approval in the conversation, one command at a time.
- When the owner corrects the agent, the general rule goes into a persistent instruction file. `skill-maintenance` later turns repeated corrections into skill edits, but only when the owner asks.

## Install

The installer shows what it would do and changes nothing until you pass `--apply`.

```
scripts/install                       # dry run
scripts/install --apply               # link skills into ~/.claude/skills and ~/.agents/skills
scripts/install --apply --principles  # also add the principles to ~/.claude/CLAUDE.md and ~/.codex/AGENTS.md
scripts/install --only claude         # one harness
scripts/install --print-hooks         # print the hook config to paste yourself
scripts/install --uninstall --apply   # remove every link and block it added
```

Rules the installer follows:

- It links each skill folder. It never copies, so `git pull` updates every harness.
- It never replaces a folder or a link it did not create. A name that is taken is reported and skipped.
- With `--principles` it adds one marked block to your global instruction file. It never touches text outside that block.
- It uses `CLAUDE_CONFIG_DIR` and `CODEX_HOME` when they are set, and `~/.claude` and `~/.codex` when they are not.
- It never edits hook or settings files. You paste the printed hook config yourself. See `hooks/README.md`.

## How the layers fit

1. `principles/core.md` holds what applies to most tasks. It is short on purpose.
2. A skill holds the procedure for one kind of task. The agent loads it only when the description matches.
3. A hook holds a check that is exact, fast and rarely wrong. It needs no model.
4. A repository's own instructions and skills come first. Each skill here says to follow the project's own skill when one exists.

## Check the repo

```
scripts/validate
```

It checks skill format, links, personal paths, secret patterns, JSON files, runs the hook tests, and installs and uninstalls into a temporary home folder. Pass `--denylist FILE` with a private list of terms that must not appear.

## Limits

- The source history starts in 2024 and is dense only from 2025-10. Older habits are thin.
- The owner's messages to agents are the main source. Preferences the owner never had to state are missing.
- The hooks have unit tests and one live run in Claude Code. They have not been run inside Codex.
- `evals/RESULTS.md` says what was measured. Anything not listed there is an expected benefit, not a measured one.
- `principles/core.md` lists open questions where the evidence conflicts.

## Keeping it current

Ask an agent to "update my skills from the last weeks". The `skill-maintenance` skill reads new sessions, proposes small edits with their evidence, and waits for approval. Nothing collects sessions in the background.

## License and attribution

This repository is public to read, but no open-source license is granted yet. All rights stay with the owner until a license file is added. The fifteen workflow skills come from a team skills repo that the owner wrote for an employer; the owner chose to copy them and is responsible for that choice. No other third-party skill text is included. Formats follow the public Agent Skills specification and the public hook documentation of each harness.
