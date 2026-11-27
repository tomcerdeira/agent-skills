---
name: cost-reduction-pass
description: Finds and ships measured cost cuts across infrastructure, CI, vendors and LLM usage, and caps paid runs. Works read-only first from real invoices and usage meters, ties each saving to the billed meter it lowers including downstream steps, states money per day, week and month, ranks by monthly saving against the stated goal, ships one change per PR, and proves the saving on the bill afterward. Use when the user says "reduce cost", "cut the bill", "halve", "why is X so expensive", "did costs go down", hits a vendor plan limit, hands over a cost or waste claim to check, plans a paid batch, backfill, eval or reindex, or is weighing a new vendor or external service. Do not use for the safety of a data write (use safe-data-change), for the quality of an LLM change (use llm-change-eval), for speed work with no money goal, or for a cheap fix that is really a correctness bug (fix that anyway).
---

# Cost reduction pass

This skill turns "make it cheaper" into a ranked list of cuts that each name the line on the bill they lower, then ships the ones that matter and checks the bill afterward. The owner's most frequent correction in cost work is a saving that never reached the invoice: fewer calls, fewer spans or fewer runs reported as money, a guessed price, or a breakdown that did not add up to the bill. The second is effort spent on cuts too small for the goal.

If the repository or team has its own skill or runbook for this job, follow that one and use this skill only to fill gaps.

## When to use

- A request to lower a cloud, vendor, CI, observability or model bill, or to stay under a plan tier.
- A cost claim from another agent, a report or a teammate that needs checking before anyone acts on it.
- Any run that spends real money or writes many records: LLM batches, evals, backfills, reindexes, enrichment, scraping.
- Choosing or switching a vendor, provider or external service where price is a factor.

## When not to use

- Latency or throughput work with no cost goal. Measure first anyway, but skip the bill steps.
- A cheap change that fixes a correctness bug. Ship it whatever it saves.

## Procedure

1. Write the goal as a number, for example "halve the vector store bill" or "stay on the current tier". Derive a floor from it: a cut that cannot move the goal is out of scope. With no goal given, use "largest safe monthly saving" and say so.
2. Work read-only. "Explore", "investigate" and "verify" mean change nothing and report. This includes config-only changes, because they still change production.
3. If the work starts from a claim, split it into parts and check each against code and production data. Mark each part confirmed, false or unmeasurable in the claim table of [assets/cost-table.md](assets/cost-table.md) before you propose any fix.
4. Get real numbers. Read invoices, billing exports and the vendor's usage meters through its dashboard, CLI or API, daily over a recent window of about 30 days. Never derive a price from a guess. For a unit price, quote the vendor's list price for each item type in the vendor's own unit, with the source. If you cannot find it, write "unknown". Do not publish a blended average.
5. Send the owner one batched list of questions for what billing data cannot show. Ask which vendors are on credits, prepaid, flat fee, cancelled or unused, and who owns each recurring cost with no clear user. Mark unanswered items "unknown". Never infer them from payment data.
6. Break the bill down by vendor, meter and caller. Attribute every call to the code path that makes it. Then check that the parts sum to the real bill and explain any gap before you go on. To get cost per job, compare each daily cost line with daily job volumes and assign the line to the job that moves it. Do not split the bill by event share. Unit cost times volume must explain the known monthly total.
7. List candidates. Open [references/cost-levers.md](references/cost-levers.md) for places to look in LLM, CI, telemetry, serverless and API spend. For each one, name the vendor and meter it lowers, and count the downstream work it triggers or removes: events per processed item, paid tool calls, the pipelines a write sets off. Drop any candidate that only moves cost to another tool or another step. For a candidate that turns off a log or telemetry source, run the parity check in the decision rules first.
8. Put money on each candidate per day, week and month, with the assumptions shown. Fill the candidate table in [assets/cost-table.md](assets/cost-table.md). Rank by monthly saving against effort and drop items under the floor from step 1. If the goal needs a product trade-off, such as less retention or fewer users served, say so plainly.
9. Present the ranked list from low-hanging fruit to long efforts. Behavior stays identical unless the owner accepts a stated trade-off. When the owner picks between options, the default is the biggest safe monthly saving. Ship only the items the owner picked.
10. Ship config-only wins first, such as retention, schedules and sampling. Then ship one PR per larger item, so a regression or a flat bill points at one change. Run old and new on the same real input and treat any output difference as a regression.
11. Before a paid run, open [references/paid-run-guard.md](references/paid-run-guard.md) and follow it. This covers backfills, evals, reindexes, live vendor tests and new external API clients.
12. After each change ships, schedule a check for the day the bill shows the effect, because bills lag by days. Compare equal windows before and after, from billed numbers, with paid money split from credits. Report the result in dollars per day.
13. Report only proven savings as savings. A cut whose effect is not yet on the bill goes in a separate "shipped, unmeasured" list. Then find the next biggest consumer and repeat.

## Decision rules and tradeoffs

- Measure the size of the problem before you build the fix. If an optimization or extra refresh has no measured impact, close the idea. The owner asked "is it necessary?" at least 4 times. The exception is a trivial one-line fix with no risk.
- Reduce usage before you pay more. When a plan limit or a slow build appears, look at how the product uses the vendor or machine first: caps, batching, dedupe, skipped work. Upgrade only when the usage is core and cutting it would harm users.
- Model each vendor the way its contract bills. For a flat-fee contract, count the monthly fee and track credits used. Do not charge a per-request price. On any cost page or report, show two totals: money actually paid, and gross spend before credits.
- Turning off a log drain, telemetry source or observability add-on needs a parity check. Compare the same time window in the tool of record and list what would be lost, service by service. Decide per service. After the change, confirm logs, traces and monitor inputs still arrive. Before you delete noisy logs, classify them and read the noisy ones for real bugs.
- Challenge default retention windows and sampling rates. Confirm the current value first, then size it to the real recovery or audit need.
- Add a cache only after you measure the repeat rate. Put it once, at the service that owns the source, with a TTL and a hit header. On serverless, an in-process cache rarely hits and saves nothing, so use a shared store. Default to cached reads, and force a refresh only where freshness is the point.
- Before you reduce a CI job or test, state what risk it covered and whether the change lets a regression through. Keep every gate. Open [references/cost-levers.md](references/cost-levers.md) for the CI, LLM, serverless and external API levers that held up in the owner's work.
- Prefer removing a dependency or a duplicate tool over tuning it, but test that it is removable first.
- Run expensive per-user or scheduled jobs for fewer users, on a schedule: opt-in, or only for users who used the last result. Lower limits that no real run ever reaches.
- Track AI spend per environment with separate keys. When preview spend is high, find what triggers model calls there, such as crons, tests or manual runs, before you treat it as real usage.

## Common failures (ranked)

Counts are approximate and overlap.

1. Savings stated in operations, spans or runs, a blended or invented price, a change in one tool booked as a saving on another vendor's bill, or a breakdown that does not sum to the invoice. About 13 units, several with repeat corrections.
2. Unmeasured or tiny cuts: optimizations proposed with no impact numbers, or items worth a few dollars a day when the goal was to halve the bill. About 10.
3. Calling a cut done without a before and after on the bill. The owner asked "did costs go down?" or "do a before and after" about 8 times.
4. Paid runs with no estimate or cap, a full reindex or backfill listed as required when a targeted script was enough, and retry storms that burned all credits. About 7.
5. Cutting a CI gate, a telemetry source or retention without stating what risk it removes or checking parity.
6. Upgrading a plan or buying bigger machines before reducing usage.
7. Gross spend shown as paid while a vendor was on credits, or a per-request price charged for a flat-fee vendor.

## Done when

The report shows:

- The goal and its floor, and the claim table if the work started from a claim.
- A breakdown that sums to the real bill, with any gap explained.
- The candidate table, with each row tied to a vendor and meter, priced per day, week and month, and ranked.
- One PR per shipped item, each with output parity on the same real input.
- A before and after on equal billed windows, paid split from credits. Unmeasured items are listed apart, with the date of the scheduled check.

## Exceptions and limits

- Vendor evaluation evidence is thin. Open [references/vendor-evaluation.md](references/vendor-evaluation.md) only when you choose or switch a vendor or provider. Do not stretch it into general procurement advice.
- A saving threshold such as "drop it if under $100 a month" appeared once, in text an agent drafted. Treat it as an example. The owner's own rule is to size against the stated goal.
- Credentials, billing exports and invoices may hold secrets or account ids. Do not paste them into reports. Quote totals and meters.
