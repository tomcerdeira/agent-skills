# agent-skills

Personal skills, principles, hooks and workflows for coding agents. Everything here was distilled from the owner's own work history: what the owner told agents, corrected, rejected and repeated over about two years. It is not a copy of any company's rules or code.

It works with Claude Code and Codex. The skills follow the open Agent Skills format, so other harnesses that read `SKILL.md` folders can use them too.

## What is in it

| Folder | What | Loaded |
|---|---|---|
| `principles/core.md` | The short always-on layer: hard limits, working modes, strong preferences, open questions | Every session, if you opt in |
| `skills/` | Thirteen task skills plus fifteen workflow skills, each a `SKILL.md` with optional `references/` and `scripts/` | Only when a task matches the description |
| `hooks/` | One standard-library Python guard with pre-action and post-action checks, and its tests | Only if you add it to your harness config |
| `workflows/` | Three short chains that say which skills to use in which order | When you ask for one |
| `evals/` | Test cases, a runner and the last measured results | Never; for maintainers |
| `docs/` | Compatibility, method, knowledge map, evidence for each principle | Never; for maintainers |
| `scripts/` | `install` and `validate` | You run them |

## Skills

| Skill | Use it for |
|---|---|
| `root-cause-debugging` | A bug, "still broken", a second failed fix |
| `prove-it-works` | Proof before "done" on visible behavior; checks after a deploy |
| `ship-readiness` | Risk report before a merge, the PR flow, risky production changes |
| `spec-before-build` | Explore first, then a plan another agent can run |
| `delegation-briefs` | Sub-agent briefs, handoffs, unattended runs, close-out |
| `safe-data-change` | Scripts, backfills, repairs, deletes on real data |
| `schema-and-query-review` | Table design, migrations, slow queries |
| `cost-reduction-pass` | Measured cost cuts, caps on paid runs |
| `behavior-preserving-refactor` | Cleanups and refactors, proving code unused |
| `ui-build-rules` | UI state, loading, lists, design options |
| `llm-change-eval` | Prompt, tool and agent changes measured on real runs |
| `house-code-style` | Layout, naming and errors for new projects, services and features |
| `skill-maintenance` | Updating this repo from new evidence |

### Workflow skills from the team catalog

The owner wrote these for a team skills repo and uses them daily. They were copied here on 2026-11-27 with company names, addresses and setup details removed. The evals do not cover them.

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

Private repository, all rights reserved by the owner. The fifteen workflow skills come from a team skills repo that the owner wrote for an employer; the owner chose to copy them and is responsible for that choice. No other third-party skill text is included. Formats follow the public Agent Skills specification and the public hook documentation of each harness.
