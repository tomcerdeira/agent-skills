---
name: ui-build-rules
description: Builds or changes user interfaces the way the owner wants. Applies the owner's taste (calm, dense, few icons, no nested cards), reuses the nearest existing component, the project's component kit and icon set, changes only what was asked, keeps sibling pages consistent, keeps view state in the URL, makes loading states match the real layout with no flashes or jumps, updates every view after a write, runs list filters and exports on the server over all rows, and retires replaced features completely, background jobs included. Offers 3 to 5 quick local mockups when a design is unclear or rejected. Use when adding or changing a page, component, list, table, filter, dialog, loading state, mutation, dashboard or mobile layout, when the user says "make it nicer", "I don't like it", "redesign this", or when a feature replaces or removes an older one. Do not use to prove a finished UI change works in a browser (use browser-verify), for backend-only work, or for a copy change or a one-value style tweak.
---

# UI build rules

This skill makes an agent build UI the way the owner would review it. The corrections the owner made most often were decoration nobody asked for, view state lost on reload, loading flashes, hand-rolled widgets and new pieces that did not match their siblings. Each step below prevents one of those before the owner has to see it. The taste rules are the owner's preference, not universal truth.

If the repository or team has its own UI guide, design system rules or skill for this job, follow that one and use this skill only to fill gaps.

## When to use

- Any change to what a user sees: a page, component, dialog, list, table, filter, chart or dashboard.
- A new mutation (create, edit, delete) in an app with lists or caches.
- "Make it nicer", "I don't like it", "redesign this", or a request with no visual spec.
- A feature that replaces, merges with or removes an older one.

## When not to use

- Proving the change works in the real flow. Use `browser-verify` after this skill.
- Backend work with no UI effect.

## Procedure

1. Find the component that renders today. Confirm it is the version in use, not a legacy copy, and read the default branch, not a stale feature branch.
2. If the work adds a feature, or replaces, merges or removes one, open [references/feature-checks.md](references/feature-checks.md) and [references/replace-and-retire.md](references/replace-and-retire.md) now, before you build. Finish the removal items before you report.
3. Find the nearest sibling: the most similar element on the same page or elsewhere in the app. Copy its header style, spacing, radius, loader, toast, hover, disabled and mobile handling.
4. Search the repo and its installed packages for an existing component before you write a control. Use the project's component kit and icon set. Never hand-write an SVG icon, a raw HTML control the kit covers, or an import of a package that is not installed. If the kit lacks the piece, say so before you build a custom one.
5. Write down what the request names. Change only that. Moving an element keeps its style. Do not add fields, sections or debug text, and do not remove working features such as a search input or a selection outline. If a side change seems needed, name it and ask. In unattended runs, leave it out and report it.
6. When you fix a pattern, apply the same fix to every variant, breakpoint and page that repeats it. This is the same change in more places, not an extra change. List the places in the report.
7. Apply the taste defaults in "Decision rules" below. On "make it nicer", subtract before you add.
8. List every piece of view state: filters, search, sort, page, page size, active tab, open item, expanded sections. Put each in query params. Omit a param when it holds the default or "all", remove it when the user closes what it opens, and use repeated keys for several values (`?status=open&status=done`). Use the app's one URL-state helper, or add one shared helper if none exists. Make items real links so cmd-click opens a new tab. Keep sensitive and short-lived state out of the URL. Per-device conveniences can use browser storage, and preferences that should follow the user go on the server with the user record.
9. For every region that waits on data, open [references/loading-states.md](references/loading-states.md) and follow it.
10. For every write, list each view and cache entry that shows the changed data, including other pages, sidebars and counters. Update each one optimistically, close the dialog at once, and restore the old state if the request fails. Invalidate only those entries. Never invalidate every query and never reload the whole page. Make anything the user creates reachable from the main navigation at once.
11. For a list, table, picker, filter, export or dashboard, open [references/list-page-checklist.md](references/list-page-checklist.md) and check every item.
12. On user actions, navigate at once and let the destination show its skeleton. For create-then-open, make the id on the client, navigate, and let the server confirm. Prefetch the likely next item. Never add a delay, a fade or a dim to hide a slow path. Remove the slow path.
13. For background jobs and agent runs started from the UI: run independent items in parallel, show each item's status, and poll only items still in progress. Keep job state on the server so a reload keeps it. Give each state the user can act on (working, waiting for an answer, done, failed) its own look in every list that shows it. An error opens a detail view with the raw error.
14. For mobile, change the mobile layout freely: bottom drawers for dialogs, one icon menu for secondary actions, the project's existing mobile hook. Then confirm the desktop layout did not change and no width scrolls sideways.
15. For a change to layout or look (not a text or one-value tweak), take before and after pictures of every screen you changed, at desktop and phone width, in light and dark mode where the app has both themes. Put them in the PR or the report.

## When the design is unclear or rejected

1. On a rejection, restore the rejected part to what it was first. "I preferred before" means revert that part, not try a third idea.
2. If one or two value tweaks (padding, size, color) already failed, stop tweaking. Change the structure: orientation, layout or component.
3. Offer 3 to 5 clearly different options. Make each a standalone static HTML file in a scratch folder outside the product code, built from the real data shape with realistic values, and label them A to E. Open them locally for the user. Do not touch product code yet.
4. When the user wants to try options inside the real app, put 3 or 4 variants behind a temporary switcher on the preview instead.
5. Apply the picked option, mixing parts if the user asks. Then delete the mockups or the switcher and the unpicked variants.
6. When the direction itself is disputed, explore on a separate branch and close it without merging once a direction is picked.
7. Only when the user invites an expert pass ("do a pass as a UI/UX expert", "be bold") make opinionated structural changes yourself. List each one in the report.

This replaced rounds of small tweaks described in chat. From 2026-10 on, the owner picks from concrete options.

## Decision rules and tradeoffs

Taste defaults. These are the owner's preference. A design system, a brand guide or an explicit request beats them.

- Color: black, white and greys. Check hover, focus, selected and disabled states, because default accent colors leak in there. Color is fine when the design system sets it, when it carries meaning (status, a group color the user picked), or for the one element that must stand out.
- Density: one text size per role, one scroll area, no card inside a card, no label the layout already implies, no dead space, one control per action. Show that a row scrolls with a soft fade at its edge, not a visible scroll bar.
- Icons: few, and never an icon and a text label on the same button. See "Exceptions and limits" for text buttons versus icons.
- Motion: a short fade or a small slide, and closing mirrors opening. If an animation still feels wrong after one fix, remove it. Use CSS keyframes for looping indicators.
- Theme: internal tools are dark only, with no toggle. Product surfaces follow the product.

Behavior rules:

- Feedback: one channel per action. Use a toast for an undo window or a background result, not to repeat inline feedback.
- Automate reads and derived lookups (run them on load or save, not behind a button). Never auto-open a panel, auto-focus a field or auto-select the first item.
- Show names, emails and labels, never ids or schema field names. Format numbers and dates for people ("1.2M", "Mar 2019").
- Use real data or show nothing. Never fill a chart, demo or filter with made-up values. Mockups for picking a layout are the one exception, and they still use the real data shape.
- When a requirement, quota or plan blocks an action, disable it and explain why on hover. Keep login-gated actions pressable and send the user to log in, then back.
- Hide sections with zero data. Hide a metric whose data is missing instead of showing zero.
- Confirm destructive actions in one dialog that lists every side effect. Never open a modal on top of a modal. Fire sends and other outward actions only on an explicit click for that exact item, never from an effect, a navigation or an animation state.
- Server or client rendering (React and Next.js app-router style projects only): fetch on the server and keep client components as small leaves inside server ones, never the reverse. Do not fetch, redirect or reset state in `useEffect`. Do it on the server, in middleware, in the event handler or during render. Wrap async parts in Suspense instead of awaiting the whole page. Use the framework link and image components. If server rendering blocks interaction, as on admin tables or tab switches that reload everything, move that page to client fetching with a query cache, and make the smallest change that does it. Until 2025-10 the owner wanted server rendering everywhere. The rule softened when the work moved to interactive admin and chat apps, so part of the change may be project type, not taste.
- Optimistic updates (step 10) replaced an older rule of flipping a control only after the server confirmed. Keep confirm-first only where the user must see the server result before going on.
- When the owner is present, iterate on the local dev server and commit and push only when told.

## Common failures (ranked)

Counts are units of evidence, not messages. Some single units stand for 10 to 20 sightings.

1. Decoration: extra colors, decorative icons, badges, nested cards, showy motion, a look the owner calls AI-generated. 28 units.
2. View state lost on reload: filters, tabs, open items or pages held only in component state or browser storage. 16 units.
3. Loading flashes: the wrong or a double skeleton, "Loading..." text, a default value that changes, an empty state before data. 15 units.
4. Hand-rolled UI: raw SVG, native controls the kit covers, near-copy components, imports of packages that are not installed. 14 units.
5. A new piece that does not match its siblings, or a fix applied to one variant only. 13 units.
6. Extra steps and grabbed focus: a wizard for a short form, a manual button for an automatic lookup, an auto-opened panel. 13 units.
7. A stale view after a write: a list that needs a reload, a full-page reload, every query invalidated. 12 units.
8. Parallel copies and half-done retirements: an experiments page, v1 and v2 copies, a removed path old data still needed, a job left running. 12 units, one of them a production break.
9. Filtering only the loaded page, or a silent cap such as a top-50 slice or a one-page export. 11 units.
10. Unasked changes and silent removals: a restyled button, a moved toast, an added field, a removed input. 10 units.
11. Background work shown badly: the whole list refreshed on each poll, job status lost on reload, a waiting agent that looks done. 10 units.
12. Client-side habits in a server-rendering app: whole pages made client, `useEffect` fetches, loading flags to hide flicker. 9 units, about 60 messages.

## Done when

The report shows:

- The sibling component and the kit component the change copied or reused.
- What the request named, any side change left out or asked about, and every place the same fix went.
- The list of view state and the query param for each.
- For each write, the views updated and the result of a test that does the action and visits each other view without a reload.
- The load-sequence check from the loading reference, per region.
- Before and after pictures at desktop and phone width, light and dark where the app has both.
- For a replacement or removal, the completed retire checklist with its log check.

The browser pass itself runs under `browser-verify`. Use it next to verify the change in the real flow.

## Exceptions and limits

- A user who asks for a new visual language on purpose: drop the taste defaults and step 3. Keep the scope, state, loading, write and list rules.
- The server and client rules apply to app-router style React frameworks. In other stacks keep the intent: no flash of wrong auth state, data fetched before render where the framework allows.
- Unresolved: text buttons or icon buttons with a hover label. The owner asked for text-only buttons in 2026-10 and for icons with hover labels ten days later, both after many feedback rounds. Copy the sibling buttons on the same page.
- Unresolved: a short delay before a skeleton versus a skeleton from the first frame. One unit asked for the delay and many asked for a skeleton at once. Default to the first frame. This anti-flash delay is a different thing from the masking delays step 12 bans.
- Unresolved: when search fires. Default to no request per keystroke, abort stale requests, and Enter for expensive searches.
- Unresolved: page switching versus load more versus infinite scroll. The trend is toward continuous lists. Copy the sibling list in the same app.
