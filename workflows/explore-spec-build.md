# Explore, spec, build

For a new feature, a redesign, or a migration. Skip it when the change is small and the pattern already exists next door: copy the pattern.

**Inputs.** The request or ticket text, unedited. Any design, example, or reference the owner named.

| Stage | Skill | Output handed on | Owner decides |
|---|---|---|---|
| 1. Explore, read-only | `explore-report` | How the current system works, what can be reused, why the existing parts exist | |
| 2. Options | `explore-report`; for UI, `ui-build-rules` (quick mockups to pick from); for model behavior, `llm-change-eval`; for tables, `schema-and-query-review` | Two options with a recommendation, or mockups | Which option |
| 3. Spec | `explore-report` | A plan a fresh agent can run: scope, non-goals, phases, commit points, closing gates, open questions | Go to build |
| 4. Build | The plan, with `orchestrate` if phases run as sub-agents | The change on one branch and one PR per repo | |
| 5. Prove | `browser-verify` | The real flow driven, links and test steps for the owner | |
| 6. Ship | `ship-pr`, then `soak-check` | Merged, deployed, rechecked | Go to merge |

**Parallel.** Stage 1 across repos. Stage 4 across independent phases, with one orchestrator that owns git.

**Decision points.** Do not start stage 4 on an "explore" or "think about" request. If the build shows the spec was wrong, stop and update the spec before continuing.

**Done when** the closing gates in the plan pass, the owner has test steps and links, and the agent instruction files in the repo describe any new rule the work introduced.
