---
name: safe-data-change
description: Runs any change to stored data so that nothing is lost and every step can be checked. Confirms which database the connection really targets, runs a dry run first, then one record, a small sample, then all, keeps reruns idempotent and saves each result as it finishes. Requires proof before any data is dropped or deleted. Use when writing or running a script or command that writes, backfills, repairs, migrates, imports, cleans up or deletes stored data, moves data between stores, changes backup retention, or when the user says "backfill", "fix the bad rows", "migrate the data", "run it on everything", "dry run" or "can we drop this table". Do not use for schema design or query performance (use schema-and-query-review), or to find why the data went bad in the first place (use root-cause-debugging).
---

# Safe data change

This skill makes every write to stored data reversible, visible and safe to rerun. The owner's repeated corrections were about data lost or damaged by scripts that ran on everything at once, wrote over fields nobody meant to change, printed results only at the end, or dropped tables on confidence instead of evidence. Each step below closes one of those gaps.

If the repository or team has its own runbook or skill for data changes, follow that one and use this skill only to fill gaps.

## When to use

- A one-off script, backfill, repair, cleanup, import or data migration between stores.
- A bulk write from a file or spreadsheet, or a bulk run of paid API calls that saves results.
- A drop, delete path, retention change or snapshot deletion.
- A migration whose deploy step touches existing rows.

## When not to use

- Designing tables, columns or indexes, or tuning a slow query. Use `schema-and-query-review`.
- Finding the bug that wrote the bad data. Use `root-cause-debugging` first, then this skill for the repair.
- Read-only queries.

## Procedure

1. Size the job. Check the input size and the target table size and indexes before you write code. Stream large inputs. List every table, collection, bucket and downstream job the change touches, including pipelines a write can trigger and what they cost.
2. Confirm the target through the same runtime that will write. Unset every competing client variable (host, database name, user) except the one connection URL. Read env file values literally, never by sourcing the file in a shell. Run a current-database query (for example `SELECT current_database(), inet_server_addr()`) through that runtime and show the output.
3. Pick where it runs. For a risky change or a migration you need to test, create a disposable branch of the database with the provider's tool, or a copy when no branching exists. Never test on a shared database. Production gets the change only after the steps below pass.
4. Before a backfill, check duplicates against every store that already holds the data, and check identity and ownership attribution for each record. Filter to the rows that still need the change. Skip ambiguous rows and list them.
5. Write the script to the skeleton in [references/data-script-checklist.md](references/data-script-checklist.md). Open it now. [assets/resumable_batch.py](assets/resumable_batch.py) is a runnable example of the pattern.
6. Read the finished script end to end and list every side effect. Remove each change nobody asked for, such as a relabel, a re-sort or URL encoding of raw values. Ask about any you are not sure of.
7. Dry run. Show counts and files for matched, unmatched, needs-update and skipped. Get the user's go before the first real write.
8. Run on one record. Check it end to end, in the stored row and in the product if it shows there. Then run a small sample, then everything. Keep the originals and mark new copies visibly until spot checks pass.
9. Verify. Every row the run touched has the expected value. Done, not found, errors, skipped and not attempted add up to the input size. A second run skips every finished item and writes nothing new.
10. Fix the source. A backfill repairs data the bug already wrote. Then fix the write path and show that new records arrive correct, so the backfill is never needed again.
11. Clean up. Delete temporary branches, copies, test rows, env values and paused jobs you created. List what you removed and anything left on purpose.

For any drop, hard delete, snapshot deletion or retention change, open [references/drop-data-proof.md](references/drop-data-proof.md) before step 7 and complete it.

## Decision rules and tradeoffs

- Sample size. Use about 5 records when a person will check each one by hand. Use 50 to 100 when the run is paid or bulk and you check aggregates. For a paid run, state the cost per item and the expected total first, and agree on a cap.
- Partial updates set only the fields the caller sent, with dotted paths for nested values. A merge fills gaps and keeps existing values. Creation and first-seen timestamps are set on insert only. When a new value cannot be produced, keep the old one.
- Keep old record ids in a migration, so references, links and subscriptions stay valid. Move referenced records before the records that point at them. Never delete from the source store during a move.
- Treat an empty result that should never be empty as an error. Do not save it. Retry a fixed number of times, then put the item in the errors file.
- Deploy-time migrations hold DDL that finishes in seconds. Run row backfills in batches outside the deploy job. Older guidance (2025-10) said to backfill a new non-null column in the same migration. Do that only when the table is small enough that the backfill also finishes in seconds. Otherwise add the column nullable or with a default, backfill in batches, then add the constraint.
- Never undo an applied migration by deleting its file. Write a forward fix. Write a down migration only where the runner supports one.
- A repair on production data backs up the current values of each affected row and writes with a guard that skips rows changed since the read. Scope deletes to exactly the bad records, never the whole table.
- For writes matched from a sheet or a fuzzy source, give each match a confidence, apply only high-confidence rows, and ask about the rest. Never write placeholder text as data.
- The owner prefers reversible states over hard deletes for business records: a status such as deleted or parked, excluded from user queries. This does not apply to legal or privacy deletion.
- Before you delete shared state, check that no other record still references it.
- Who runs it. The agent may run the change on an isolated branch, or on a shared or production target after the user's explicit go. Without that go, hand over the exact command. From 2025-12 to 2026-07 the owner asked three times to get the command and run it by hand. From 2026-09 the agent ran migrations on database branches, and one production repair after a go. The evidence for agent runs on shared targets is thin, so ask when unsure.
- Never answer an interactive destructive prompt from a migration or schema tool. Stop and give the user the command.
- When the user asks for a query to run by hand, use the paste-ready format in [references/data-script-checklist.md](references/data-script-checklist.md).

## Common failures (ranked)

Counts are approximate and come from the owner's corrections.

1. Dropping data without proof of where it lives now and that nothing reads it. About 13.
2. Writes that erase existing fields: a partial update that replaced a nested object, a merge that dropped external ids. About 11.
3. Script output only at the end, or only on stdout, so a crash lost everything and nobody could watch. About 8.
4. Ingestion and backfills that are not safe to rerun: refetching finished items, overwriting first-seen times, duplicating rows. About 6.
5. No dry run, no limit and no explicit write flag. About 6.
6. Paths buried inside functions instead of constants at the top. About 6.
7. Running on all data before one record. About 5.
8. Changing data nobody asked to change, such as sorting output or flipping a relationship label. About 4.
9. Answering an interactive data-loss prompt for the user. About 3.
10. A write against the wrong database because shell variables overrode part of the connection URL. Rare (2), but each case hit the wrong data.

## Done when

The report shows all of these:

- The current-database query output from the runtime that wrote.
- Dry-run counts and file paths, and the user's go.
- The one-record result and the sample result, with rows or links the user can check.
- Final counts where done, not found, errors, skipped and not attempted add up to the input size, and the path of each output file.
- For a repair, the path of the undo file with the old values.
- A rerun that skipped every finished item and wrote nothing new. Only items in the errors file may be retried.
- The source fix, or the reason none is needed.
- For a drop, the completed proof from [references/drop-data-proof.md](references/drop-data-proof.md).
- The list of temporary resources removed.

## Exceptions and limits

- Scripts that finish in seconds on a local database skip steps 3, 7 and 8. Steps 2 and 6 still apply.
- Do not take a manual snapshot when automatic backups already cover the change. Confirm that they exist and how to restore from them.
- This skill does not cover rollbacks of a deploy, or the design of the tables being changed.
