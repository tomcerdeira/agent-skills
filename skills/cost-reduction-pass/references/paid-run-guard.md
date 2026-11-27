# Paid-run guard

Open this before any run that spends real money or writes many records. Examples are a model batch, an eval, a backfill, a reindex, an enrichment or scraping pass, and a live test against a paid vendor. Also open it when you write or change a client for a metered external API.

## Before the run

- [ ] State the expected total cost and the cost per item, with the list price and volume behind each. Include every paid step per item, such as model tokens, web searches, page reads and provider lookups, not only tokens. The owner asked "why so much?" about a high estimate several times, then picked the small first pass.
- [ ] Agree a dollar cap with the owner. Show the PR link and a short summary of what the run tests before you spend.
- [ ] Find which downstream pipelines the run triggers, such as scrapers, AI jobs or webhooks, and add their cost.
- [ ] Ask whether the full run is needed. Check whether organic refresh or a targeted script over the affected records gives the same result. A full reindex or backfill is rarely the only way.
- [ ] Filter and dedupe the input set first. Make per-item paid calls only for the items that survive.
- [ ] For an LLM batch, cut tokens on both sides. Drop fields the task does not need and dedupe repeated strings. Measure the size cut and check for lost facts against the raw source. Keep the output a small machine-parseable list, and let the script add ids and metadata.
- [ ] Replace model calls with code where the input already decides the answer. Keep the output shape and prompt version unchanged so existing rows do not re-run.
- [ ] Use the cheapest model that fits each delegated or bulk task. Keep the top model for hard reasoning.
- [ ] Run the cheapest check that answers the question first. A capped canary of a few dollars on the hosted build comes before an eval that costs hundreds.

## Staged run

1. Run 1 item. Read the output and the real cost.
2. Run 50 to 100 items. Check results, cost per item against the estimate, and failure rate. For LLM jobs that need a human read of each output, a pilot of 5 to 10 is common before hundreds.
3. Run all, with checkpoints per item so a restart skips finished work.

Stop and report if the cost per item is above the estimate or the cap is near.

## During the run

- [ ] Stop retrying on out-of-credits, quota and payment errors. Open a breaker that pauses every caller of that provider, and put the provider on cooldown.
- [ ] Retry transient errors a small, bounded number of times with delay. Set timeouts to how long the call really takes, then fall back.
- [ ] On a rate limit for one credential, put the item back to pending and move on.
- [ ] Read remaining quota from response headers or a usage endpoint. Route to the fallback before the limit, not after the first 429.
- [ ] Model rate limits by the longest window. If the monthly limit is reached, an hourly reset does not matter. Stop calling with a credential that has reached its limit.
- [ ] Use a paid fallback, such as a proxy or premium API, only when the cheap path fails, and return to the cheap path on its own.
- [ ] Cache repeated requests and dedupe in-flight ones. Dedupe paid fetches globally across tenants with a uniqueness constraint on source and kind.
- [ ] When each candidate check costs money, check one candidate at a time, cheapest first. Stop on the first match, with a small hard cap on tries. Use parallel calls only when latency matters more than cost.
- [ ] Skip calls that cannot return data.

## Recurring and scheduled jobs

- [ ] Add a staleness rule, a daily spend or count cap, and a filter to active users.
- [ ] Add a kill switch that works without a deploy: a value read at run time, such as a database row. An env var does not count where a running deployment keeps its old values.
- [ ] Gate per-user jobs behind opt-in or recent use.
- [ ] For a quota-limited provider, set the daily share as monthly credits divided by days to reset. Restart at a low share and check after about 2 and 24 hours before you raise it. If you raise a share for a short time, schedule the reminder to lower it.

## Stop and after

- [ ] When told to stop, kill the process and prove it stopped: no process left and no new output.
- [ ] Log the full cost of each run, including paid tool calls, and the batch total.
- [ ] After a generator bug is fixed, rerun only the affected records and spot-check them. Never repeat expensive work that cannot change the result, such as rerunning a search only to save it.
