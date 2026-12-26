---
name: browser-verify
description: Verify a user-visible change by driving the real flow in a logged-in browser against the freshest deployment. That is the required proof before calling UI work done. Use when a change affects what users see or do, when the user asks to "try it out" or "check the preview", or as the done-gate after UI fixes. Also covers prod-vs-preview A/B comparison.
---

# Browser verify

A passing build is not "done" for user-visible work. Done means the real flow driven in a real browser against a deployment that verifiably runs your code. Roughly a third of all recorded agent corrections are fixes claimed complete that the user's own manual test disproved. This skill is the countermeasure.

## Step 0. Verify the environment before trusting any result

Stale environments have produced phantom results repeatedly. Before testing:

- **Deployed targets.** Confirm the deployment you're about to test embeds the commit you're verifying, deployment SHA or ref via the platform's CLI or API. If the project uses manually-repointed aliases, confirm the alias points at the NEW deployment. Some aliases never move on their own.
- **Local dev servers.** Confirm the server's process start time postdates the last commit. Kill stale instances first. Never test against a server you can't date.
- If the environment is stale, fix that first. Results from a stale environment are worse than no results.

## Step 1. Attach to a real, logged-in browser

Preferred setup: a CDP-debuggable Chrome the user keeps running, already logged into the app and hosting platform. Connect to the existing instance. Never launch a fresh profile if one is running. If it's down, launch it:

```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-profile &
```

Then drive it with your environment's browser tooling, agent-browser CLI against port 9222, or native browser tools.

- After `agent-browser --cdp 9222 tab new`, run `agent-browser --cdp 9222 set viewport 1400 900` and reload. Without it, virtualized lists can stay as grey placeholders and look like a bug in the branch.
- Wait for a condition, not for a time. Use `agent-browser wait <selector>`, `wait --text <text>` or `wait --load networkidle`. Do not put `sleep` before a browser command. A fixed sleep is too long on a fast page and too short on a slow one.
- On a page backed by live data, never click by text. A text match once hit a settings chip and sent a real write. Take `snapshot -i` and click a ref you checked.
- In T3 Code, the `preview_*` tools open a tab the user can watch. Use them when the user asked for a browser check and no CDP Chrome is up. The tab renders about one frame a second between tool calls, so it cannot prove an animation. Check the wiring there and ask the user to watch the motion in a real browser.
- Close every browser and dev server you started, also after a failure or a timeout, and check that the process is gone. Never stop one that another session or the user started.
- If no logged-in browser can be reached, say so in the report and name the flow the user must drive. Do not report the change as verified.
The user's logged-in Chrome profile carries real sessions. Never log out, change credentials, or perform destructive account actions through it.

If auth is needed on a throwaway identity instead: create a disposable user with a team-domain email, authenticate via the auth provider's magic-code flow, and delete the user afterward. Never exercise flows that trigger side effects, webhooks or emails, on real non-team accounts.

## Step 2. Drive the actual flow

- Exercise the specific path that changed, including the variant code paths, for example clicking a suggestion AND typing plus submitting, first-run AND reload. Missing a sibling code path is a recorded failure mode.
- Capture proof: screenshot(s) of the working state, plus the console or network check when relevant.
- For UI polish work, compare against the feedback, screenshots or component paths the user gave, before declaring the round done.

## Step 3. Cross-check the data plane

When the flow writes or reads data, confirm the stored side matches what the UI showed. Query the store read-only. UI-looks-right with wrong-data-behind is a recorded failure mode.

## Prod vs preview

When diagnosing "works in prod, broken in preview", or the reverse: run the SAME input on both, capture both results side by side, and diff behavior before touching code. Differences in environment, env vars, aliases, stale deploys, explain many "bugs". Rule those out first. Step 0 on both targets.

## Report

State what you drove, on which deployment or SHA, what you observed with proof, and what you did NOT cover. If anything was verified only by build or typecheck, say so explicitly. Don't let it ride under "done".
