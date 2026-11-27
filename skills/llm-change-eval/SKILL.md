---
name: llm-change-eval
description: Changes what a model does in a product and proves the change with numbers. Reads real run traces first, decides for each step whether the model, the prompt or plain code owns it, designs tools from run data, runs old and new on the same real inputs, checks that the new path really ran, grades judges against raw source data, and rolls out in stages with a tested kill switch. Covers prompts, tool schemas and descriptions, agent structure, model or effort choice, LLM pipelines and batch jobs. Use when the user edits a prompt or tool, swaps a model, redesigns an agent, asks "is this better?", "why is the agent slow, costly or wrong", "evaluate the runs", "compare with production", "should we try this technique", or plans a bulk or scheduled LLM job. Do not use for cost work that does not involve model usage (use cost-reduction-pass), or for plain UI work on an agent chat with no change to what the model does.
---

# LLM change eval

A prompt that reads better can return worse results. The owner rejected one rewrite that returned 0 results where the old prompt found matches. This skill makes every change to model behavior start from real runs and end with a before and after comparison on the same inputs. It also keeps decisions that code can make out of the model, and rules the model breaks out of the prompt.

If the repository or team has its own eval harness, runbook or skill for this job, follow that one and use this skill only to fill gaps.

## When to use

- A change to a system prompt, tool schema, tool description, model, effort level, sub-agent layout or agent framework.
- An agent is slow, costly or wrong and nobody knows why.
- A new LLM judge, classifier, reranker or approval gate.
- A claimed technique ("CSV tool output is cheaper", "agents need only two tools") the user wants to try.
- A job that runs a model over many records or on a schedule.

## When not to use

- Cost work with no model involved, such as queries, hosting or vendor calls. Use `cost-reduction-pass`.
- A pure refactor where the rendered prompt and tool definitions stay byte for byte the same. Diff them to prove it, then skip the eval.
- Proving a finished non-LLM change works. Use `browser-verify`.

## Procedure

1. Write the goal as numbers before you change anything. Examples are cost per run, median and slowest wall time, results found, wrong results and tool failures. Record the current values as the baseline.
2. Read real runs first. Pull production runs over a fixed period. Read the actual tool queries, inputs and outputs, not only the final answers. Group failed and retried tool calls by cause, rank the groups by count, and pick the top few to fix together. If failures are not logged, fix the logging first, because each failed call costs a model step you cannot see.
3. Fix in this order: broken tools and queries, then tool descriptions, then the system prompt. Look for steps that every run repeats and fold them into one tool. Open [references/tool-design.md](references/tool-design.md) whenever you add or change a tool, a schema, a tool description or the system prompt.
4. For each step you touch, decide whether the model, the prompt or plain code owns it. Open [references/model-or-code.md](references/model-or-code.md) for the decision table and for choosing between a script, one prompt, an agent loop and sub-agents.
5. Build a fixed input set from real stored runs: about 10 inputs that cover different question types, plus every input from the failure groups of step 2. Save the input ids in a file so later rounds reuse the same set. For a judge, attach the raw source record to each input as the answer key.
6. State the cost of one eval round before you run it. A paid run with no stated total needs the user's approval.
7. Run old and new on the same inputs yourself. Do not wait for the user to test. Change one thing per round. If the difference is small, run each input again, because one run of a model is one sample.
8. Check that the new path ran. Count calls to the new tool or branch per run. If competing tools let the model skip it, remove them for the test or adjust the prompt, and write down what the test exercised. A test where the new path never ran says nothing about the approach.
9. Compare whole runs in [assets/eval-comparison.md](assets/eval-comparison.md): results (same, extra, wrong against the baseline), wall time, tokens and cost, tool-call count and sequence, failures. Read the real outputs of at least three inputs. Treat every lost result as a regression until you explain it.
10. Decide from the numbers. Ship, run another round on the same set, or close. If two or three rounds do not move the goal from step 1, say so and propose closing the experiment. Compare each round with the last one or two.
11. Roll out a replacement pipeline in stages. Run it on a random sample of real inputs against production first, for example 10 and then 20. Then turn it on for an allowlist, then for a capped percentage. Test that the kill switch stops new work before you widen. Keep the old path frozen as the rollback, and delete it only after a soak period the user agrees to.
12. After deploy, read production traces again. Show the failure rate before and after, and prove that any new spans or trace fields appear in production data.

## Decision rules and tradeoffs

- Judgment goes to the model and its prompt. Invariants and deterministic transforms go to code. This replaced an earlier "prompt first, few guardrails" stance. The early stance already allowed a guard after an observed failure, and the later rules apply exactly that.
- Never grade a judge against a stored verdict from an earlier model. That measures agreement, not correctness. Grade against the raw source record or human labels.
- Tune a judge with concrete cases where it was wrong, then rerun exactly those cases. Look at errors in both directions: good items it dropped and bad items it passed.
- Evaluate a new model, judge or reranker offline on a labeled set before you wire it into previews or production.
- For a hyped technique, audit current code against the claim, check production runs for the claimed behavior, then build a small version on a branch and compare with and without it on the same queries. Adopt it only on the numbers.
- To make a cheaper model or effort level work, diff its runs against the expensive level on the same inputs. Turn the gaps into prompt rules, then rerun every level with the same rules before you choose.
- When you replace an agent implementation, reach parity with the old one first. Keep a parity checklist with percent complete. Improve only after parity.
- Make every run inspectable. Store queries, results, pages read, the reason for empty output, the model id, tokens and cost, failures included. Give each run an id and a copy-as-JSON export. Admins read the full trace from the same store users read. End users never see tool names, raw errors or internal diagnostics; map them in the presentation layer.
- Staged rollout fits the replacement of a production pipeline. The owner decides by blast radius: a prompt tweak on a low-traffic feature with a revert path can ship straight after the eval. For ordinary ticket work, add no rollout flag unless the user asks, as the core principles say.
- Open [references/batch-jobs.md](references/batch-jobs.md) before any bulk or scheduled model job.

## Common failures (ranked)

Counts are approximate and come from the owner's history.

1. Weak evals: a prompt rewrite accepted without real inputs, a judge graded against another model, an approach rejected from a test where the model never used it, an optimization that got faster and lost results. About 10, counting the lost-result optimizations.
2. Heuristics around a model decision: keyword lists, score guards, hand-picked category members, a hardcoded persona. About 8 incidents.
3. A prompt rule trusted as a constraint. A prompt said "never repeat a question" and the output repeated questions. A model rewrote user templates that had to stay exact. About 3.
4. Expensive work on every request: enrichment for every result, a heavy run for every chat message, a background agent mixed into the user agent. About 3.
5. Internals shown to users: raw tool names, raw error text, diagnostics in the chat. About 3, one repeated in the same session.
6. Experiment rounds reported as small wins while the stated goal never moved. Three rounds once passed this way.
7. Telemetry fixes that never fired in production because nobody checked the data.

## Done when

The report shows all of these:

- The goal numbers from step 1 with baseline and new values.
- The input set ids and the filled comparison table for old and new.
- Call counts proving the new path ran.
- For a judge, accuracy against raw source data or human labels.
- A recommendation from the numbers: ship, iterate or close.
- For a shipped change, the rollout stage, the kill switch test result, and the failure rate from production traces after deploy.

## Exceptions and limits

- When may a model verdict alone trigger an action? Unresolved. The owner once pushed a reviewer to approve and reject more on its own, with corroboration rules. Later the owner said never to auto-act on a verdict, and kept a wrong output costlier than a missing one in batch runs with little review. Until this is settled, let no model verdict alone trigger a destructive or outward action. Treat flags as a review queue, and treat a low flag count as "candidates found", not "the rest are fine". Before any gate acts alone, write down what a false positive costs and show the error rate in both directions on real cases.
- With no runs yet, build the input set from hand-checked real records instead of traces.
- With human-labeled ground truth, use it and skip the raw-source grading step.
- Tool granularity is not one fixed rule. See the open question in [references/tool-design.md](references/tool-design.md).
