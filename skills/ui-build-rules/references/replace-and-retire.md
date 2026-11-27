# Replace and retire checklist

Open this at step 2 of the procedure, before you build, when a change replaces, merges, migrates or removes a feature. Finish the removal items before you report. Two failures drive it. A deletion of a legacy path broke old user records in production. A retired page left its background job running and costing money.

## Replacing a feature

- [ ] The new version goes on the existing routes and URL formats. No parallel experiments page, no v1 and v2 copies, no "old" and "new" names. Git history keeps the old version.
- [ ] Existing links and bookmarks still open the right thing.
- [ ] Old user data moves into the new experience eagerly, by a backfill, so users see everything at their first visit.
- [ ] List every code path that existing records still need: old formats, old sessions, records missing a newer field, version zero. Keep each one, or migrate the data first.
- [ ] Test with real old records from a copy of production data, edge cases included, not only fresh fixtures.
- [ ] Before merge, compare the branch with the default branch feature by feature. Restore anything that silently disappeared, such as an explanation panel or a sort option.
- [ ] Question platform defaults that break what the feature promises, such as session expiry or retention. If users must be able to resume at any age, keep the state in your own store.
- [ ] When a new feature overlaps an existing one, extend the existing one and reuse its components. Name a reused feature for its new role, not its origin.

## Removing a feature

- [ ] Remove the UI entry points and routes.
- [ ] Remove the endpoint and any integration that only this feature used.
- [ ] Stop and remove its background jobs, scheduled tasks, crons, queues, agents and workers.
- [ ] Remove its config and environment variables.
- [ ] Requests for the retired option get a clear "not supported" error with the right status code, not a deep failure.
- [ ] At the next scheduled run time, check the logs and confirm nothing ran. Put the time and the result in the report. If that time falls after the session ends, report the time and the log line to look for, and leave it as an open item.

## Pausing instead of removing

- [ ] To turn a feature off for a while, disable it with one switch and leave the code.
- [ ] Offer the user another path, such as a contact address, where the feature was.
- [ ] Pausing a UI also pauses the background work that feeds it. Check it the same way as a removal.

## Exception

A side-by-side experiment is fine when the user asks for one. Delete the loser when the choice is made.
