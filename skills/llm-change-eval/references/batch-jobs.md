# Batch and scheduled LLM jobs

Open this before any job that runs a model over many records or on a schedule. Work through it in order.

## Before the first run

- [ ] Move repeated deterministic steps (exports, downloads, parsing, formatting) into scripts. The model does judgment only.
- [ ] Put a cheap reject step in front that decides from the input alone. Mark rejects with a flag.
- [ ] Compress each input. Dedupe repeated strings and drop fields the task does not need. Measure the size cut, and check a sample of compressed inputs against the raw source for lost facts. If you try other formats, pick by measurement and keep the simplest one that wins.
- [ ] Shrink the output to the fields you need, in a machine-parseable shape such as a JSON array of `{id, decision, reason}` with a short reason. The script adds ids and metadata afterward, so the model does not spend tokens on them.
- [ ] Batch several items per call where the task allows it.
- [ ] Choose the model. Bulk classification can go to a cheaper model or agent with a written handoff, once a pilot shows it matches the expensive one.
- [ ] Estimate the total cost from the pilot. State it and the cap to the user before the full run.

## Staged scale

- [ ] Run 1 item. Read the output.
- [ ] Run a pilot of about 10 when a person must read each output. Check results and cost per item.
- [ ] Run 50 to 100. Check results, cost, and the share of each decision.
- [ ] Run the rest only when each stage looked right.

## Recurring jobs

- [ ] A staleness rule, so a record is regenerated only after a set age.
- [ ] A daily spend or count cap.
- [ ] A filter to active users or live records only.
- [ ] A kill switch read at run time (a database row or a remote config value) that stops new work without a deploy. An env var does not count where a running deployment keeps its old values. Test it once.

## Reading the results

- [ ] Treat flags as a review queue, not as actions. A model verdict alone triggers no destructive or outward action.
- [ ] A low flag count means "candidates found", not "the rest are fine". Review the uncertain bucket before drawing conclusions.
- [ ] With little human review, count a wrong output as costlier than a missing one.
- [ ] For reviewer-facing output, show the score breakdown, then the assessment, then 2 to 5 bullets. Keep source data apart from generated text.

## After a generator bug fix

- [ ] Rerun generation for every record the bug touched, after the fix deploys.
- [ ] Spot-check the new output against the raw source.
