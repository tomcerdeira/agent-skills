# Prove it unused before you delete it

Open this at step 8, before any deletion. Every item you delete needs one filled row of the evidence table at the end. A passing build, a zero-caller hit from a code-graph tool, or a grep for the full literal path is a lead. None of them is proof.

The owner challenged unproven deletions at least 6 times. Wrong deletions broke files that still imported a "removed" package. In one route audit, 4 of 9 routes flagged dead were in use.

## For every item

1. Find out why it was added. Run `git log -S '<name>' --oneline` and read the commit and its PR. If the reason still holds, keep it. If it served a problem that is solved, delete it.
2. Define the full caller set before you search. That is every repo that could call it, scripts, CI files, Dockerfiles, deploy config, cron and job definitions, runbooks, docs, and other services. Write the list down.
3. Grep with reach across that whole set. The recipes by type are below.
4. Check real usage where data exists: request logs, traces, metrics, database stats. Use a window of weeks, not hours. Count with span or request metrics where you can, because some platforms drop log lines past a per-request cap.
5. Check that nothing would recreate it, such as a migration, a seed script, an infrastructure template or a startup routine.
6. Check whether the deploy pipeline applies the change for you, such as migrations, before you run anything by hand.
7. If the audit of a large, old set finds nothing to remove, distrust it. Search again with a different method.
8. If a caller may exist outside what you can search, report the item and do not delete it.

## Recipes by type

- Functions, classes, modules. Search the symbol name and the file path without extension. Check dynamic imports, string-based lookups and test helpers. Code reachable by construction from nowhere (no route, no caller, no registry entry) needs only this step.
- Routes and endpoints. Grep the last path segment, not the full path, in every client and runbook, because clients build paths from a prefix plus a segment. Then count real requests to the route in logs. A route an operator calls from a runbook counts as used.
- Entries invoked by name, such as tools, jobs, plugins, commands or handlers in a registry. Search the name as a string in config, prompts, schedules and database rows. Never delete one on zero-caller evidence alone.
- Packages and dependencies. Grep `from 'pkg'`, `from 'pkg/...'` subpath imports, `require(`, and the package name in config files, scripts and build tooling. Then remove it, reinstall from the lockfile, and run build and tests.
- Config keys and env vars. Grep the name in code, CI, container files, deploy config and docs. List where the hosting platform sets it. Remove it from every place in the same change, including example env files.
- Database indexes. Read the query plans of the real queries that touch the table, using `EXPLAIN` on production-shaped data. In Postgres, read `idx_scan` in `pg_stat_user_indexes` and check when stats were last reset in `pg_stat_database.stats_reset`. An index that enforces a unique or primary key constraint is in use even with zero scans.
- Tables, collections and fields. Search every service that reads or writes the store, including analytics jobs and exports. Check row writes over a recent window. Audit read-only first and return only the items with evidence. Delete in a later pass.
- Jobs, schedules, scripts and one-off tools. Check the scheduler for a last run time and who triggers it. Delete a one-off script once the problem it served is solved. Do not keep it in case.
- Deployed resources such as buckets, queues, functions or services. Check traffic or access metrics, and search infrastructure templates and every repo for the resource name.
- Pieces left from an old layout, such as bridge packages or sync jobs after a consolidation. List each one and prove it unused like any other item.

## Deleting

- Delete fully: code, tests that only covered it, config, env vars, dependency entries, docs and runbook lines. No commented-out leftovers.
- When a file mixes dead and live code, split it and keep the live part. Do not delete the file whole.
- When you remove a comment line, check that no code on the same line goes with it.
- When you retire a system, sweep the whole codebase for remaining references (imports, env vars, docs, config) before you call it done.

## Evidence table

Put one row per deleted item in the report.

| Item | Why it was added | Caller set searched | Grep result | Usage data and window | Recreated by | Verdict |
|---|---|---|---|---|---|---|
| `GET /v1/export/legacy` | 2025 CSV export, replaced by the jobs API | web, mobile, admin, runbooks, CI | segment `legacy`: 0 hits outside the route file | 0 requests in 30 days of logs | none | delete |
