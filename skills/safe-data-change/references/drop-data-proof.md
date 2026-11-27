# Drop-data proof

Open this before you drop a table, collection, index, bucket, snapshot or whole database, before you add or run a hard delete path, and before you change backup retention. Complete it before the dry run in step 7 of the procedure.

The owner answers "are you sure?" with a request for evidence, not with trust. Confidence is not proof. Each item below needs output you can paste, such as a query result, a grep result or a backup listing.

## Checklist

1. Where the data lives now. Name the new location. Count rows or documents in the old and the new place and show that the counts match, or explain each difference.
2. No code reads or writes it. Search every live repository for the table, collection or key name, including code that creates it on startup, migrations that recreate it, scheduled jobs and analytics queries. Skip repositories that are archived or no longer deployed, and say which ones you skipped.
3. No new writes. Check the newest write timestamp, or the access or operation counters, since the cutover. A recent write means something still uses it.
4. The deployed code has the removal. Confirm the running deployment includes the commit that stopped using the data, not only the default branch.
5. A backup exists. Confirm a recent backup holds the data and say how to restore from it. Check that it holds the values, not only that the backup file or key exists. Do not take a manual snapshot when automatic backups already cover the data.
6. Exact names. List each item you will drop. Also list the items with similar names that you will keep, so nobody confuses them.
7. Shared references. For a delete path, check that no other record, group or membership still points at the data. Check that every dependent record type is cleaned up in the same delete.
8. Rollback. State how to undo it and how long the undo window is.
9. For large data, wait for a soak period after the cutover before you drop it, and let the data owner pick the retention.
10. Retention or snapshot changes. Say in plain words which recovery ability goes away and which copies remain.
11. Wait for the owner's yes. Do not drop on a general approval given earlier for something else.

## Message to the owner

Send this before the drop, filled in:

```
Drop request: <exact items>
Keep (similar names): <items>

Where the data lives now: <location>, counts <old> vs <new>
Readers and writers found: <none, or list>. Repos searched: <list>. Skipped: <list and why>
Last write: <timestamp>
Deployed code without it: <deployment id or commit>
Backup: <which backup, when taken, how to restore>
After the drop we lose: <recovery ability, in plain words>
Rollback: <steps>, possible until <date>

OK to drop?
```
