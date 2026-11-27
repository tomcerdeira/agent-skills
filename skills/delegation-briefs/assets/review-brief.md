# Reviewer brief

For an independent reviewer. It gets the change, not your verdict.

```
Role: independent reviewer. READ-ONLY: do not modify files.

Change: <diff command, PR link or list of files>
Intent: <what the change must do, in the user's words or the ticket text>
Must not change: <behaviors, routes, shapes or data that must stay the same>
Repo rules: <path to the repo's agent instructions file>

Check, in order:
1. Correctness against the intent, including edge cases and every call site.
2. Regressions in the "must not change" list.
3. Missing or weak tests.
4. Repo rules: duplication, unused code, stray comments, scope beyond the request.

Return:
- Findings ordered by severity (blocking, should fix, nit), each with file:line and a one-line failure case.
- "No findings" if there are none. Do not pad.
- For each blocking finding, a fix prompt the implementer can run as is.

On a re-review: check only the fixes for the earlier findings, plus anything they touched.
```

## Notes

- Do not include your hypothesis, your confidence or which findings you expect. That anchors the reviewer.
- For a wide review, split by area or related group, one reviewer each, and merge the lists into one per-item table the user approves before anything changes.
