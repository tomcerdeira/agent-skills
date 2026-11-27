# Eval results

Last run: 2026-11-27. Raw answers stay outside the repo.

## What was measured

### Hooks

`python3 hooks/tests/test_agent_guard.py`: 14 tests pass. They cover triggers, non-triggers, overrides, opt-in rules, bad input, Codex-style input and a time limit. One live run in Claude Code, on an earlier version of the script, showed a post-action message reaching the agent and a pre-action block working beside an older guard. No live run in Codex.

### Repo validation

`scripts/validate` prints `OK`: skill format, links, personal paths, secret patterns, JSON, hook tests, and an install and uninstall round trip in a temporary home folder.

### Activation (proxy)

`evals/run.py activation --model codex`. One model reads all descriptions and one request, and names the skill it would load. 38 cases: 30 where one skill should load, 8 where none should.

| Run | Skills listed | Right skill | Stayed quiet |
|---|---|---|---|
| This repo only | 12 | 29 of 30 | 5 of 8 |
| With 51 other installed skills as distractors, run 1 (before description edits) | 63 | 26 of 30 | 6 of 8 |
| With the same distractors, run 2 (after description edits) | 63 | 24 of 30 | 5 of 8 |
| This repo only, after the skill merge of 2026-11-27 (40 cases: 31 and 9) | 25 | 28 of 31 | 5 of 9 |

The first three rows and the effect test below were measured before four skills were removed (`prove-it-works`, `ship-readiness`, `spec-before-build`, `delegation-briefs`). Their cases now point at the skills that replaced them. The effect test was not rerun.

After that run, `ship-pr` got the merge risk report and `handoff` got a close-out mode. In a rerun of six cases, "can I merge?" loaded `ship-pr` and "wrap up the session" loaded `handoff`; "address the nine review comments" still loaded nothing. In the last row of the table, "CI is green, can I merge?" and "address the nine review comments" loaded no skill. `ship-pr` and `babysit-pr` trigger on an order to ship or babysit, not on a question about readiness. A request to draft a message loaded `unslop`, which is intended.

What the misses show:

- With distractors, three to four misses per run went to another installed skill with the same job (PR babysitting, handoff, orchestration). That is the intended order: a more specific skill wins.
- The same request can land differently between runs. The two distractor runs differ by two cases.
- `behavior-preserving-refactor` loads on small rename and extract requests where no skill is needed. The cost is extra reading, not a wrong action.
- A cutover plan went to `spec-before-build` instead of `ship-readiness` in both late runs. Both skills fit.

### Effect, with and without (proxy)

`evals/run.py effect --model codex --grader codex`. The model answers each of 30 cases twice: once with `principles/core.md` and the expected skill in its prompt, once with neither. A grader scores both answers against the case's checks without knowing which is which.

| | Checks passed (of 116) |
|---|---|
| With principles and skill | 87 (75%) |
| Without | 66 (57%) |

Per case: 15 better with, 13 the same, 2 worse with (`spec-for-other-agent`, `cost-llm-bill`).

Largest gains: `data-backfill` (5 against 1), `maint-update` (4 against 1), `debug-timeout`, `data-drop`, `refactor-dead-code` and `llm-prompt-rule` (each 2 more). Flat at a low score for both arms: `verify-prod-claim`, `verify-after-deploy`, `ship-infra-cutover`, `refactor-split-file`, `llm-model-choice`. The cause is not known. The grader's per-check verdicts were not saved.

## Limits of these numbers

- One run per case, one model family, and the same family graded. Run-to-run noise is at least two cases.
- The model could not use tools. The test scores the plan it states, not what it does.
- Codex kept its own system prompt and the skills installed on the machine, so "without" is not a bare model.
- The author of the cases also knew the skills. The cases come from held-out evidence, but the checks were written by hand.
- Claude models were not measured. Calls were rate-limited on the day.
- Nothing measures the hooks or the skills over real work across weeks.

## Expected, not measured

- Fewer "done" claims without proof, and fewer unasked commits and merges, in real sessions.
- That the always-on principles are worth their context cost on tasks where no skill loads.
- That the skills trigger correctly inside each harness's own router.
- That the guard's default rules stay quiet enough in daily use.

## Run it again

```
evals/run.py activation --model codex
evals/run.py effect --model codex --grader codex --out /path/outside/repo/effect.json
```

Use a Claude model id in place of `codex` to run through the Claude Code CLI.
