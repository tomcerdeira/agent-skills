# Usual suspects

Open this at step 4 of the procedure. Each entry is a bug class that caused real, repeated failures. Check the ones that match the symptom before you form a hypothesis. When you find one, search the codebase for the same pattern in other places, as step 9 says.

## The fix "did nothing"

- A cache sits between you and the result. Check the browser, the framework data cache, the CDN, any read-through cache and prefetching.
- The running build is older than your change. Look for an old deployment or preview alias, a worker or job started before the deploy, or a stale tab.
- One service of several points at the wrong instance, for example a frontend preview calling the production backend.
- Dev and production builds behave differently. Compare both.
- A health endpoint is green while the feature route fails. Health checks skip auth, secrets and downstream services.

## Dates and times

- A date-only value parsed as local midnight shows as the previous day for users west of UTC. Treat date-only values as plain strings or parse them in UTC. Test with the machine timezone set west of UTC, for example `TZ=America/Los_Angeles`.
- Zero-based months: a missing `+ 1`.
- Ranges that break at month end or year end.
- Two views of the same value read different source fields. One uses the start date, the other the end date.
- A query that filters on a timestamp drops rows where that timestamp is null.
- A scheduled job that sends twice or never. Walk its state over time through the first run, a success, the next day and an error, and make the date math idempotent.

## Lists, pagination and keys

- Filter or sort applied after `skip` and `limit`, so page 2 is wrong.
- A cache key that leaves out a parameter that changes the response, often the page or a filter.
- UI list items keyed by array index, so state or data jumps between rows. Key by a stable id.
- Items that vanish or the wrong item opens after refresh or scroll: check what marks an item read or done, and whether indexes shift.
- Joins by array position instead of by id.
- Id sets from several filters concatenated instead of intersected.
- Totals that do not add up: count distinct keys when a join duplicates rows.

## Async and control flow

- An `await` placed so a progress poll starts only after the long request ends. Start the request, then the poll.
- A job state machine with a path that never reaches a terminal state, often on zero items or missing data. Test the empty case.
- A task that reports success after a step failed.
- An upstream that sometimes takes longer than the client timeout, so retries spike. Check for an existing async callback path before you add retries.
- Work awaited after the response is sent, so request duration equals some timer value. Look for that background hold before blaming the handler.

## Error paths

- A `catch` that returns an empty list or default, so callers never see the failure. A retry or rollback that depends on the error arriving never runs.
- A fake or mock that throws where the real dependency returns empty. Read the real dependency before writing "when X fails, do Y".
- A fallback chain that logs the last provider's error instead of the most relevant one.
- A guard added earlier that hides an impossible case. Find why the case happens.
- A display bug fixed in a shared layer such as the HTTP client or serializer. The rewrite changes bytes that other code hashes or compares. Fix it where the value is shown.

## Data and scope

- Legacy rows without a newly added scope field, such as tenant or owner, disappear behind the new filter. Decide explicitly whether to include them.
- The data lives in a different table or collection than you assumed. Confirm where each record is stored.
- A filter that limits a check to one entity type with no evidence that the others lack the data.
- An empty result the product should support usually means the query is built wrong, not that no data exists.
- "Only N exist" may be "we capped at N". Check the store directly.
- Upstream units and formats differ from what you assumed, such as seconds versus milliseconds or string versus number ids.
- Matching that fails on case, `www`, a trailing slash or a query string. Normalize both sides before comparing.

## Integrations

- The outbound request differs from what you think. Print its URL, ids, headers and cookies and compare with a client that works.
- The provider changed its contract. Replay a few real failed requests by hand with `curl` or a tiny script.
- To find which headers or params matter, remove them one at a time until the request stops reproducing.
- Protocol or spec version mismatch: confirm which transport and version is in use before reading docs for a neighbour variant.
- Rate limits with no docs. Record each limit hit and recovery time before you guess the real limit.
- A bug in a third-party package. Check whether a newer version fixes it before you patch it locally.
