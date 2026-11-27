# UI done check

Open this at step 5 for any change a user can see on screen. Run each item in a real browser against the environment you proved in step 4. Agents in the owner's history often claimed visual fixes and matches that were not on screen, so each item needs a screenshot or a read value.

## Before you look

- Use a tab of your own, not a tab the user is working in. Open a fresh tab at the exact URL the user reported, against the user-facing alias.
- Confirm the page loads the new build, for example by a visible marker or the loaded asset names. A stale tab or cache shows old code.

## Widths and browsers

- Check a desktop width and a phone width. For responsive work, also check the largest common phone widths and use a device simulator when one is available.
- For mobile web changes, check each main mobile browser engine, not only one.
- After a change for mobile, confirm the desktop layout did not change, and the reverse.
- Look for horizontal scroll at every width.

## States and themes

- Light and dark, when the app has both.
- Hover, focus, selected and disabled states of every control you changed.
- Every variant of the component, and every place the shared component renders.
- The flow survives a reload. Filters, tabs, open items and pagination stay put where the app keeps them in the URL.

## Layout

- Check the alignment of every element in the row or toolbar, not only the one you touched.
- Check the seams where two surfaces join, such as a header and a panel or a card and its footer.
- Check that long text truncates or wraps without breaking the layout.

## Against a reference or spec

- When the user gave a reference image or page, screenshot both and compare element by element within the region in scope. Name each difference.
- When there is a written spec or a feedback list, check each item one by one on the screen with real data. Report which items are done and fix the gaps on the same branch.
- A reviewer score, even from several models, does not replace looking.

## Read past the pixels

- Console errors and warnings that the change introduced.
- Failed network requests, including 4xx and 5xx responses that the UI hides.
- Memory use, for pages that run long or stream.
- The backend honors the new option. Check the request parameters and the response, not only the control.

## Handover

- Attach screenshots of the final state, at the widths and themes you checked.
- Give the user the preview link and short steps to see the change, plus what a failure would look like.
- If the test browser cannot show the behavior, for example a throttled animation, say so plainly. Prove the wiring another way and ask the user to watch that part in a real browser.
