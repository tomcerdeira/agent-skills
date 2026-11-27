# Cost levers that held up

Open this at step 7 of the procedure, when you list candidates. Each lever still needs the meter mapping, the money figure and the parity check from SKILL.md. A lever is a place to look, not a proven saving.

## LLM usage

- Replace a model call with code where the input already decides the answer, such as parsing, formatting, id assignment or template filling. Keep the model for judgment.
- Put a cheap reject step in front of an expensive pipeline. It drops items from the input alone and marks them with a flag, not a fake score.
- Run costly enrichment on demand, per item, instead of for every result in the main path.
- Pick a model per sub-agent or task. To make a cheaper model or effort level work, diff its runs against the expensive one on the same inputs, turn the gaps into prompt rules, and re-evaluate all levels.
- Compress batch inputs and shrink output schemas. Measure the size cut and the lost facts.
- In agent loops, look at what passes through the model on every step. Cut fixed prompt text that is resent each step and large tool outputs the model does not need.
- Read production traces before you tune. Each failed tool call costs an extra model step, so broken tools are often the cheapest win.
- Skip reruns that change nothing. Keep the prompt version and output shape stable so old rows do not re-run, and do not rerun expensive work only to save its result.
- Log the dollar cost of each call during development so you can judge a prompt or model change on cost.

## CI

- No CI on draft PRs, in every repo.
- Batch related fixes into one push so CI runs once.
- Move heavy suites to a nightly schedule instead of every push to the default branch.
- Use fewer, larger jobs to cut per-job setup time.
- Skip unaffected apps, and verify that each one really skips. Docs-only changes skip heavy suites.
- Drop a build that another system already proves.
- Fix wasted work before you buy bigger machines.
- Work in rounds. Rank by measured bottleneck, ship the top items, measure again, then pick the next round.

## Logs, telemetry and retention

- Pick one observability tool of record. Remove duplicate drains and paid add-ons after the parity check.
- Treat sampling as a cost setting. Confirm the current rate before you change it.
- Challenge retention defaults. Ask why the window is not shorter.
- Run change-tracking monitors daily unless faster detection is needed, and track only production.

## Serverless and jobs

- Heavy work does not belong on the request path. Answer at once and do the work in the background.
- Back off scheduled jobs when idle. Skip a run while the previous one is still running.
- Do not raise idle timers or timeouts to hide a slow call. Billed time grows, and the slow call stays. Fix the call.
- Move long batches to a durable workflow with per-item steps instead of one long function.

## External APIs and data fetches

- Filter and dedupe before per-item paid calls.
- Compute the work first, then fetch only as many credentials or quota as it needs.
- Audit forced refreshes and switch callers that do not need freshness to the cache.
- Expire tracked targets that nobody needs after a grace period. Mark repeated not-found results as errors for a human instead of retrying forever.

## Unused resources

- For a recurring cost with no clear user, ask the owner. Once they confirm it is unused, remove it and check that the next bill drops.
- When a nightly job fills cost metrics for a recent window only, backfill the old days once so history is correct.
