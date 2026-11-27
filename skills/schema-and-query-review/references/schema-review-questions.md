# Schema review questions

Open this at step 2, after you fill in the proposal table and before you show it. These are the questions the owner asked, in roughly the order they came up. Answer each one in the proposal or change the design.

## Does it need to exist

1. What query, write or constraint needs this table? If the answer is "it might be useful", cut it.
2. What needs this column? A column that backs a known query, constraint, hot index or required audit is fine. Anything else goes.
3. Can a `status` and an `updated_at` replace these timestamps and flags? Put run history and failure counters in their own records, not on the main row.
4. Is this a table that holds one flag or one timestamp per user? Move it onto an existing row or drop it.
5. Can this value be derived at read time instead of stored? A stored derived value drifts from the truth.
6. Does an existing table already hold this data? Query it and add an index before you add a copy.
7. Is this short-lived progress state (a UI spinner, a poll)? Do not persist it. Durable job state (leases, retries, status) does belong in the database.

## Where it belongs

8. Who owns or produced each record? Attach it there by id.
9. Am I copying fields from another record? Reference it by id and read it when needed. Copied fields once left profile pages showing stale names.
10. Does each source keep its own data? For data from several providers, the owner's current rule (since 2026-08) is a thin identity row linked to per-source records, merged at query time. It replaced a priority merge into one record. A merge that fills gaps still fits one record with several fill-in sources, such as a form.
11. Which store does this belong in, and why? Pick by access pattern and lifetime. List the stores that already exist before you add one.

## Keys and identity

12. Which id is stable? Check a real response from the provider. Handles, slugs and URLs change.
13. Is there a unique constraint on the stable id, or on the natural pair?
14. Does anything match on a name alone? Names are not identity.
15. Does a data move keep the old record ids so references survive?

## What the database enforces

16. Is a fixed set of values an enum type with a default?
17. Is dedupe a unique constraint, and is the write an upsert? Check what the conflict clause really guarantees. It does not make array elements unique.
18. Is case-insensitive matching done by the database operator or collation, not by lowercasing in code?
19. What is the delete behavior of each foreign key, and did someone ask for it?
20. Are the column types the real ones from the schema, not guesses?

## Shape

21. Do these kinds share most fields? Shared fields in typed columns, the rest in a JSON column with indexes on the paths queries filter.
22. Do they have mostly different fields? Then one table per kind may fit better. This line is unresolved; show both options.
23. For a new id scheme or a denormalized copy, what does it do to indexes and query plans?

## Existing data and contracts

24. What happens to rows already stored?
25. Do old records still read under the new schema? If not, add a narrow fallback read for legacy records only.
26. Is the wire change additive? New fields optional, older producers still accepted.
27. Did the rule change everywhere it applies: schema, parser, sanitizer, prompt, docs? Grep for the old wording.
