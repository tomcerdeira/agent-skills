# Data script checklist

Open this at step 5 of the procedure, when you write or review a script that changes stored data. [../assets/resumable_batch.py](../assets/resumable_batch.py) shows most of these items in about 200 lines of standard-library Python. Run its `selftest` to see a dry run, a resume and an empty result handled.

## Skeleton

Check each item. If one does not apply, say why in the report.

- Input and output paths are constants at the top of the file, not inside functions.
- The default mode is a dry run. Only an explicit `--write` flag changes data. The dry run logs each planned write.
- A `--limit` option, so the first run can process one item.
- Input comes from a file or a query that you saved to a file, so the run is repeatable.
- Results go to a new output file. Never overwrite the input.
- The script appends each result as soon as it lands, so a crash keeps every finished item. With batched writes a result lands with its batch, so use a batch size of 1 for slow or paid work.
- Separate files for not-found or unmatched items and for errors.
- Reruns skip items that already have a result, and backfills select only rows that still need the change (for example `WHERE field IS NULL`).
- Duplicate ids in the input are processed once. Upserts or unique keys stop duplicates in the store. A first-seen timestamp is never overwritten. History is appended, not replaced.
- Writes go in batches, with one bulk statement per batch instead of one call per row.
- A progress line shows done, skipped, error counts and the total, at a steady interval.
- The absolute path of every output file is printed at the start and at the end.
- An empty result that should never be empty counts as an error and is not saved.
- Input order and raw values stay as they are unless the task says to change them.
- Large inputs are streamed, not loaded whole.
- The final summary checks that done, not found, errors, skipped and not attempted add up to the input size.
- A cleanup or reset script names every table or collection it must touch, and you checked each one.
- With several rate-limited credentials, a failing one is paused until its reset time and the next one is used. Keep any partitioning the user already sized for the limits.

## Repair guard

For a repair of production data, add these on top of the skeleton:

1. Save the list of affected records and their current values to a file before any write. That file is the undo.
2. Write with a guard that skips a row changed since you read it, such as a revision check or compare-and-set: `UPDATE ... WHERE id = $1 AND updated_at = $2`.
3. Count the skipped rows and report them. Do not retry them blindly.
4. After the run, read back each row and compare it with the expected value.
5. Keep a record of every write, so the change can be removed later.

## Paste-ready query

When the user wants a query to run by hand, put every input in one params block at the top so they change one value. Query the source database, not an export.

```sql
WITH params AS (
  SELECT 'replace-me'::text AS account_id,
         DATE '2026-01'  AS since
)
SELECT o.id, o.status, o.updated_at
FROM orders o, params p
WHERE o.account_id = p.account_id
  AND o.updated_at >= p.since
ORDER BY o.updated_at DESC
LIMIT 100;
```
