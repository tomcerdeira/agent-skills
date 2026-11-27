# Loading states

Open this at step 9 of the procedure, for every region that waits on data. The rule behind all of it: never render a state you are about to replace.

## Rules

- Show one skeleton per region, shaped like the final layout: same rows, columns, heights and widths. One skeleton per result type when a list mixes types.
- The skeleton matches the current URL state. A filtered list with the detail panel open shows a list skeleton and a panel skeleton, not the default page skeleton.
- If you do not yet know which layout will render, show a neutral loader, not a guess. A wrong skeleton that switches to the right one is a flash.
- Never show "Loading..." text in content, a generic placeholder title, or a default value that changes when data arrives. A count of 0 that becomes 12 is a flash.
- Never show the empty state before the data has loaded. "No items yet" must wait for a real empty answer.
- Keep the skeleton until the data is ready. Do not show a blank step between the route skeleton and the content.
- Show the skeleton again on pagination and filter changes, in the same place, so nothing shifts.
- Keep the reading position stable while content arrives. No scroll jumps.
- Do auth checks and redirects before render, on the server or in middleware, so a logged-out user never sees the app for a frame and a logged-in user never sees the login page.
- A surface that must hold text, such as the browser tab title, gets an explicit loading label ("Loading report..."). Test that the real title replaces it, on hard reload too.
- A short action inside a button may use a spinner in the button. That is the one place a spinner is fine.
- Show final titles and timers from the first frame.

## Fix the cause of flicker

When a region flickers, find out which render shows the wrong state and why. Usual causes:

- State that starts at a default and is set in an effect after mount. Compute it during render, pass it as initial data from the server, or read it from the URL.
- A redirect in a client effect. Move it to the server or middleware.
- A loading flag added to hide the flash. It hides the symptom and usually flashes in another order. Remove it and fix the source.
- Two loading boundaries for the same region, so one skeleton replaces another.
- An exit animation that removes an element and puts it back. Derive "should show" during render instead of setting it in an effect.

Do not add a delay, a dim or a fade to mask the flash.

## Load-sequence check

Do this before you report the change.

1. List every region that waits on data, for each route and sub-route.
2. For each region check: one skeleton, the same shape as the content, the current URL state.
3. Walk the sequence on a cold load, a hard reload, an in-app navigation, and with a panel already open, at desktop and phone widths.
4. Look for a wrong skeleton first, two skeletons in a row, empty-state text before data, placeholder titles, layout jumps and scroll jumps.
5. Confirm text placeholders, such as tab titles, get replaced when data arrives.

To see a flash that lasts one frame, turn on network throttling in the browser dev tools or record the screen and step through it.

## Open question

Whether to wait a short time before showing a skeleton is unresolved. One unit asked for a delay so fast loads do not flash. Many asked for a skeleton at once. Default to a skeleton from the first frame. If the owner asks for a delay, keep it short and reserve the space so nothing jumps when content arrives. This anti-flash delay is not a delay that hides a slow path.
