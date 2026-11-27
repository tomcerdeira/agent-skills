# List page checklist

Open this at step 11 of the procedure, for any list, table, picker, faceted filter, export, chart or dashboard. Check every item. A capped or page-local view lies to the user, and the owner rejected it each time.

## Data

- [ ] Search, sort, filters and pagination run on the server with explicit params, over every row, not the loaded page.
- [ ] Pagination applies after filtering and sorting. The count shown matches the rows the filters return.
- [ ] Nothing is sliced, capped or stopped early without saying so. If you add a limit, name it and why.
- [ ] Backend limits (max page size, max ids per request) are batching rules for the client. Batch through them. Do not show them to the user as a limit.
- [ ] The list query projects only the fields the list shows. Fetch the full record when the user opens an item.
- [ ] Typeahead uses a light search endpoint, not the full list query.
- [ ] To store a selection that matches thousands of values, store the pattern, not the expanded values.
- [ ] Facet options come from the full filtered set, so every option returns at least one row.
- [ ] Options that admins edit stay dynamic. Short fixed lists are fine for onboarding choices.

## Filter semantics

- [ ] Several values in one field combine with OR. Different fields combine with AND.
- [ ] Undefined, null and NaN params are omitted. A request never contains `status=undefined`.
- [ ] A filter dialog with an Apply button keeps draft values apart from applied ones and fetches nothing until Apply.
- [ ] The active preset is visible.
- [ ] A filter builder round-trips. Reopening the dialog shows exactly what the user built. If a shape cannot be saved faithfully, fail loudly instead of simplifying it.
- [ ] Do not block inputs in the UI that the backend already validates.

## State and display

- [ ] Search, sort, filters, page, page size and the open item are in the URL, with defaults omitted.
- [ ] Rows that open something are real links, whole row clickable.
- [ ] Default order is newest first unless the data has a natural order.
- [ ] A skeleton per row type while loading.
- [ ] When the user's filters empty the list, the empty state names the filter that did it.
- [ ] Names and labels on screen, never ids.

## Export

- [ ] The export applies the active filters and search.
- [ ] The export includes every page, not the visible one.
- [ ] The file name says the scope, such as `contacts-status-open-2026-11.csv`.

## Dashboards and reports

- [ ] Lead with an overview and trends. Few charts, plain titles.
- [ ] Internal and test accounts are excluded by default, or a toggle offers it.
- [ ] Show only stats that mean something at the real data scale. A percentage over 3 rows is noise.
- [ ] Hide a metric whose data is unavailable. Do not show zero.
- [ ] For items that need action, say exactly what is missing per item and offer a download of those items.
- [ ] A combined view of two sources filters by membership in either source. Check its totals against each source.
- [ ] Never guess which record a cost or an event belongs to. Show it as unattributed.
- [ ] Every number comes from real data.
