---
name: schema-and-query-review
description: Designs and reviews tables, columns, indexes, migrations, queries and the API shapes on top of them the way the owner does. Makes every table and column name the query or constraint that needs it, keys on stable source ids with unique constraints, lets the database enforce rules, keeps migrations short and ordered, checks triggers and table size before writing or querying, runs new SQL against a real database, compares old and new query results, and keeps API contracts strict with filtering before pagination and no silent caps. Use when the user asks for a data model, a new table or column, a migration, "why is this query slow", a database alert, a new list or search endpoint, a cache in front of a query, or a review of any of these. Do not use to run data scripts, backfills, repairs or deletes (use safe-data-change), or to hunt a bug whose cause is unknown (use root-cause-debugging).
---

# Schema and query review

This skill makes an agent propose and check database and API changes so they survive the owner's review. The owner questions every table and column, wants the database to enforce what it can, and wants proof from real data before a query or migration ships. Most corrections in the owner's history were speculative structure, a migration missing its down step or its order, queries that took two round trips or paginated before filtering, and app code that repeated a database feature.

If the repository or team has its own schema, migration or API runbook or skill, follow that one and use this skill only to fill gaps.

## When to use

- Someone asks for a data model, an ER design, a new table, column or index, or a move from a document store to a relational one.
- You write or review a migration.
- A query, page or endpoint is slow, or a database alert fired after a deploy.
- You add or change a list, search or export endpoint, a request schema, or a cache in front of a query.

## When not to use

- Running a data script, backfill, repair, cleanup or delete against stored data. Use `safe-data-change`.
- A bug whose cause nobody knows yet. Use `root-cause-debugging`, then come back for the fix.

## Procedure

1. Read what exists first: the current schema, the migrations folder, the neighbor endpoints and how the data flows today. Use them for context. Do not copy an old model into a new store, for example a document collection mapped one to one onto tables.
2. For a schema proposal, fill in [assets/schema-proposal.md](assets/schema-proposal.md). Each table and column gets the query, write or constraint that needs it. Cut every row with an empty "needed by" cell. Then walk every question in [references/schema-review-questions.md](references/schema-review-questions.md) before you show the proposal.
3. Read the real column types, constraints and triggers on every table you touch. Grep the migrations for `CREATE TRIGGER`, `CHECK`, `UNIQUE` and foreign keys on that table. Never guess a type before writing a cast or an array parameter.
4. Write the migration. Before you name the file, compare with the newest migration on the default branch and renumber yours if it moved. Default to forward-only migrations. Write a down migration only where the repo already uses them. Keep it to DDL that finishes in seconds. A non-null column on a table with rows gets its default or backfill in the same migration only when that is fast; a large backfill runs in batches outside the deploy job.
5. Run the migration and every new SQL write against a real database: a local test database or an isolated branch of production. A mocked repository test cannot see triggers or constraints. If the project builds the schema by hand in test fixtures, add the new migration there too.
6. For a query change or a slow query, follow [references/query-triage.md](references/query-triage.md). Look for a missing index before you rewrite the query.
7. For an API change, apply the API rules below. Then compare the new response shape with its neighbor endpoints.
8. Write the "existing records" note: what happens to rows already stored (migrate, leave, clean up), every manual setup step (new table, index, collection) and the order to run migrations at merge. Check that old records still read under any new strict schema.

## Decision rules and tradeoffs

- Store only what a current query, constraint or display needs. History, event tables and tracking fields wait until a feature asks for them. A `status` plus `updated_at` often replaces a set of bookkeeping timestamps. The owner prefers lean tables and will challenge each item, so answer with the concrete need or cut it.
- Reference by id. Do not copy another record's fields onto this one. A denormalized copy is allowed only for a measured hot query, and then one writer produces both.
- Attach each record to its real owner or producer, for example observations to the source that produced them, not to the entity they describe.
- Key on the provider's stable id, not on a handle, slug, URL or name. Put a unique constraint on it and keep the handle for display. Confirm which id is stable from a real API response.
- Let the database do the work: enum types with a default, column defaults, unique constraints for dedupe, a composite natural key when a pair is unique, upserts instead of read then write, case-insensitive operators instead of lowercasing in code. Set `ON DELETE` per relationship, only where the behavior is wanted. Never apply `CASCADE` everywhere.
- When records of several kinds share a JSON column, index each JSON path a query filters on with an expression or GIN index. Whether to use that shape at all is an open question, below.
- Use the fewest stores. Job state lives in the relational database with transactions. A search or vector index is a derived layer for retrieval, and change detection stays in the primary database.
- Never delete or rename an applied migration file to undo it. Write a new migration that reverses it.
- Every cap needs a stated reason that fits real data. A backend page size or id-batch limit is a batching rule for the client, not a limit the user sees.

### API rules

- Validate at the boundary with a strict schema. Reject unknown request fields with a 400. Never loosen a schema to silence a validation error; fix the caller.
- When client code forwards free text (a message, title or note) into a field with a length limit, read the schema's limit and clip on the client without splitting a surrogate pair. Run the clip once on input longer than the limit. A throwaway test is enough. Commit one only where a break costs money, security or data, or when asked.
- Filter, then sort, then paginate, all in the query. Search, filters, facets and exports cover every row, not the loaded page. Intersect id sets from several filters. Do not concatenate them.
- Paginate by default and make full fetches opt-in. Never slice or stop paging without telling the user.
- A partial update sets only the fields the caller sent, with dotted paths for nested objects. "Replace" overwrites; "update" merges.
- New endpoints return the same shape as their neighbors, numbers as numbers. Batch endpoints report success or failure per item. Keep wire changes additive: new fields optional, older callers keep working.

### Open questions (do not settle these alone)

- Table shape is unresolved. The owner has asked for a normalized relational design with foreign keys, for "normalize only where it pays" because joins cost at scale, for one table per provider, and for shared typed columns plus a JSON column. The evidence does not say where the line falls. Propose both shapes (one table per kind, or shared columns plus JSON) with the queries each serves, and let the owner pick.
- Id scheme is open: composite natural keys versus type-prefixed uuids. If you propose prefixed ids, report the effect on indexes and queries first.
- Raw payloads depend on context. For a small product feature, store the link or the fields you use. For a data platform, keep raw snapshots in object storage as the first layer. Say which case you assumed.

## Common failures (ranked)

Counts are approximate corrections from the owner, summed across sessions.

1. Speculative tables, columns and bookkeeping fields. About 26, 15 of them in one design review.
2. A migration that does not match the repo's convention, such as a missing down step where every other migration has one. About 21, all from 2024-09 to 2025-10. Newer work is forward-only.
3. Writes that erase fields the caller did not send. About 11.
4. Two queries or a per-row loop where one set-based statement works. About 9.
5. App code that repeats a database feature: lowercasing before a case-insensitive compare, read then write instead of upsert, missing delete rules. About 8.
6. Client-side filtering, filters after pagination, and silent caps. About 11 units across list pages and endpoints.
7. Loose API contracts: optional fields that should be required, transformed payloads, shapes that differ from neighbors. About 12 units.
8. Keys on mutable handles or names. About 6.
9. Not saying what happens to existing records, and copying fields instead of referencing by id. About 4 each.
10. Rare but costly: a migration number collision, a long backfill inside a migration that blocked every later deploy, an UPDATE that a trigger rejected in production, and an unindexed scan on a huge production table.

## Done when

The report shows:

- For a schema: the filled proposal table with a "needed by" entry on every row, and the answers to the open questions you could not settle.
- For a migration: the up and down (or "runner is forward-only") run against a real database, with output, and the trigger and constraint check for each touched table.
- For a query change: the index check, the old and new timing, and proof the results match on real data.
- For an API change: the request and response with an unknown field and with an over-limit text, and a filtered request on page 2 that still obeys the filter.
- The existing-records note from step 8.

## Exceptions and limits

- With a forward-only migration runner, skip the down file and say so. Plan the reversing migration instead.
- In a document store, the same questions apply, but "constraint" means a unique index and "migration" may mean a compatibility read for old documents.
- Small fixed lists (a handful of options) may filter on the client.
- This skill does not cover running backfills or deleting data. Hand those to `safe-data-change`.
