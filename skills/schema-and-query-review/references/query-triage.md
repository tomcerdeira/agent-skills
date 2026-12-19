# Query triage

Open this at step 6, for a slow query, a slow page, a database alert after a deploy, connection waits, or an instance resize. Also use the review checks at the end for any new query.

## Before you query production

1. Check the table or collection size and its indexes first. Use catalog views (`pg_class.reltuples`, `pg_indexes`) or the store's stats command, not `COUNT(*)` on a huge table.
2. On a very large table, query only by indexed fields, with a `LIMIT`, or by a known short list of ids. Sample big groups instead of reading them whole.
3. Read-only queries only. Any write belongs to `safe-data-change`.

## Triage steps

1. List recent commits that touched the slow path. Look for a new table, collection or query that shipped without an index.
2. Run `EXPLAIN (ANALYZE, BUFFERS)` (or the store's plan command) on a copy or a read replica if one exists. Look for sequential scans on large tables, sorts that spill, and row estimates far from actual.
3. Check the driver and pool:
   - One shared pool per process. No client or pool built per call.
   - No code holds a pooled connection while it acquires another from the same pool. Reuse one connection per unit of work.
   - A cap on parallel queries per request, so one user action cannot drain the pool.
   - Connections released on every path, including errors.
4. Count round trips per request. Merge queries (a CTE, `UNION ALL`, a join) before you tune application code. Reuse rows you already fetched or created instead of reading them again.
5. For each costly clause (`DISTINCT`, `ORDER BY`, a join), ask why it exists. Search every consumer, including other repos, before you remove it. Something may depend on that order or uniqueness.
6. Rank the candidate fixes in a table and start with the safe batch:

| Fix | Risk | Confidence in the risk rating | Expected gain | How to verify |
|---|---|---|---|---|
| Add index on `(a, b)` | low | high: additive, built concurrently | | plan uses it |

7. Before each change, run the old and new query on real or production-shaped data and compare the results. Commit that comparison as a test only where a wrong result costs money, security or data, or when asked.
8. Measure before and after with the same input and report both numbers.
9. After the fix, list what else could still be done, ranked from real query stats.

## Review checks for any query

- One query returns rows and total count (a window count), not two round trips. If the count is too costly, cache or estimate it and say so.
- `EXISTS` when only presence matters, not `COUNT(*) > 0`.
- `COUNT(DISTINCT key)` when a join can duplicate rows.
- Select only the fields the caller uses. Lists get list fields; fetch the full record when one is opened.
- A per-row loop of inserts or updates becomes one set-based statement or a bulk insert.
- Filters and sort run in the query before `OFFSET` and `LIMIT`. Several id filters intersect.
- A filter on a timestamp handles rows where it is null when those rows should match.
- Text matching over term lists matches whole normalized terms, not `LIKE '%x%'`. Test with one known false positive and one known match.
- A cache key holds every parameter that changes the response, page and filters included. Prefer a TTL over a bypass switch, and detect changes with a cheap hash or revision in the primary database.
- An ad hoc query handed to the user puts every input in one params block at the top, and runs against the source database, not an export.

## Containment is not a fix

Raising a timeout, a pool size or an instance size before you can name the slow call only hides it. If you do it to restore service, call it containment in the report and keep going with the steps above.
