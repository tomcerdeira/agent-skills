---
name: root-cause-debugging
description: Finds the real cause of a bug before any fix lands. Works from the real failing input, proves which code the environment runs, checks recent changes and a working reference, runs a control that could prove the hypothesis wrong, adds its own logs, and fixes the whole class of the bug instead of the one reported example. Use when a user reports a bug, says "still not working", "it worked before", "why is this failing", "find the root cause", when a fix had no visible effect, after a second failed fix attempt, or when errors, timeouts or retries spike. Do not use to prove that a finished change works before calling it done (use browser-verify), for checks after a production deploy, or to raise the accuracy of a prompt, model or classifier (use llm-change-eval).
---

# Root-cause debugging

This skill replaces guess-and-patch with an evidence loop. The agent gets the real failing case, proves where the failure starts, and only then changes code. Most wasted rounds in the owner's history came from patching before that point. The usual forms were a new variant of a failed fix, a test against a stale environment, or a confident cause nobody checked.

If the repository or team has its own debugging runbook or skill, follow that one and use this skill only to fill gaps.

## When to use

- A bug report, a wrong value, an empty result that should not be empty, or a job stuck in a state.
- A fix "did nothing", or the user says "still happening".
- Something that worked last week now fails.
- Errors, timeouts or retries rise and nobody knows why.

## When not to use

- Proving a finished change works end to end. Use `browser-verify`.
- Watching production after a deploy.
- A design or feature request with no failure involved.

## Procedure

1. Get the real failing input. Pull the stored record, the run trace or transcript, the raw upstream response, or the user's exact URL and account. Do not build a synthetic stand-in, because it usually lacks the property that causes the bug. Fetch it yourself from the database, logs or storage instead of asking the user to paste it.
2. Prove the environment runs the code you are reading. Compare the deployed commit with your head and the process start time with the commit time. Look for a cache, a stale tab or an uncommitted local change in between. In a multi-service setup, check that each service calls the instance you think it does. Confirm which system runs in production today, because a repo can hold legacy code that no longer runs.
3. Reproduce it yourself in the same conditions: environment, browser, screen width, account or tenant. If you cannot, look at it as the affected user through impersonation, session replay or their stored data before you change code.
4. Re-read the logic on the failing path for plain bugs, such as an object overwritten in a loop, a misplaced `await` or a list keyed by array index. Then open [references/usual-suspects.md](references/usual-suspects.md) and check every class that matches the symptom. Do this every time. Most causes in the owner's history are on that list.
5. Check what changed. List commits and merged PRs from the last few days in every repo the flow touches, and read the suspect commit. If a config value or behavior changed with no obvious commit, build a timeline. Note when it changed, which deploys, config edits or automated actions happened near that time, and who or what made them. Keep "happened nearby" apart from "proven cause".
6. Diff against a working reference. Find a path that works with the same input, such as the old version, a sibling page or another client of the same API. Compare inputs, headers, cookies, source fields, timezone and index base until you find the line that differs. For a third-party call, print the exact outbound payload. The bug is often in what you send.
7. Write one hypothesis in one sentence. Then run the check that would prove it wrong, not one that can only agree. If the user offered a hypothesis, test theirs first. If the log line for a suspected failure never fired, drop that suspect. With one or two samples, collect more before you act.
8. If the data still does not show the cause, add the logs yourself. Use per-step output with ids, timing per phase and attempt numbers, or save the full raw response to a file and read it. Do not ask the user for logs you can produce.
9. Fix the general cause. Never special-case the reported value, such as one role, one record or one id. Then search for every other place with the same pattern, including other records of that kind, sibling tools and other entry paths. Fix them in the same change, or state why each one is safe.
10. Run the real failing input of step 1 through the code before and after the fix. It must fail before and pass after. A throwaway test is fine. Delete it before you commit. Commit a regression test only where a break costs money, security or data, or when asked.
11. Clean up. Remove the code that earlier failed attempts added. Read what the debug logs captured and keep any useful field, then remove the logs.

## After two failed fixes

After the first failed fix, repeat step 2. The user may still run the old build. After the second, stop patching that mechanism.

1. Remove everything the failed attempts added and go back to the simple code.
2. Get hard evidence: per-step logs, a network capture, or the exact failing step of a multi-step flow.
3. Fix from that evidence, or propose a different mechanism and say in one line why the old one failed. Examples are a different state source, a server-side fetch or a simpler policy.
4. If the same kind of failure keeps needing manual reconstruction from several stores, build a debug tool first. One script or endpoint that returns everything about one run is usually enough.

## Decision rules and tradeoffs

- "Investigate", "look into" and "explore" mean diagnose and report. The owner asked for this about 18 times. Run steps 1 to 7, add temporary logs locally if needed and revert them before the report, commit nothing, and stop with a report of the cause and the proposed fix. Continue to step 8 onward only when the user asks for the fix.
- Treat a live user session, a production record or shared production state as read only. Reproduce on a copy, a preview or a test account. Put debug logs in code you run in a test environment, never in live data.
- Do not change a timeout, retry count or idle timer until you can name the slow or failing call and why it is slow. Fix that call or query first. A later timeout or retry change is containment, and the report must call it that. Setting a timeout to the measured call duration is fine. Raising it to make an error go away is not.
- Do not add a guard, filter or `try/catch` that hides an error until you know why the error happens. A catch block that returns an empty default is itself a common cause.
- Before you remove or work around code, a constraint or a migration, find out why it exists from git log, the PR or the ticket. Fix forward from that reason.
- In an outage that hurts users, restore service first with a safe fallback, such as another provider or the feature switched off. Then run this procedure. The fallback does not close the bug.
- Before you blame a vendor, rule out the simple cause. The record may be deleted, or your own request may have changed.
- Before you report a cause or a failure count, rule out benign explanations: pagination, retries by design, expected fan-out, and dev or test traffic. Say how you ruled out each one.
- Name the exact dependency and call that failed, for example which database and whether it was a connect timeout or an open circuit. "The provider failed" is not a cause.
- Split problems with different causes into separate items and fix one at a time.

## Common failures (ranked)

Counts are approximate and overlap across sources.

1. Variant after variant of a failed fix, such as a fifth regex for a date format nobody has looked at in the raw data. About 30 cases.
2. Debugging a stale or wrong environment: an old preview, a frontend wired to the wrong backend, a stale tab, an uncommitted change, the wrong database. About 20.
3. Confident wrong claims about the system, such as "no limit exists" or "the field is not in the data", read from legacy code or a stale branch. About 15. Search every layer before you say something does not exist.
4. Settling on the first plausible cause with no control, such as blaming a cache because three failing requests all missed it, while passing requests missed it too. About 10.
5. Fixing only the reported example. About 6.
6. Hiding the error or calling containment the fix, such as a broad `try/catch`, a doubled timeout or a disabled job. About 6.
7. A fix that relies on an error reaching the caller while the real dependency swallows it and returns empty. A mock that throws hides this.

## Done when

The report shows all of these:

- The real failing input failing before the fix and passing after, with the output of both runs.
- The hypothesis and the result of the control check that could have disproved it.
- The commit, config change or line found in steps 5 and 6, or a note that none was found.
- The sibling audit, listing each place with the same pattern and its status.
- A diff with no failed-attempt code and no debug logs left in it.

Then use `browser-verify` to verify the change in the real flow.

## Exceptions and limits

- With no test runner in the project, do not install one for this. Run the real input through the code before and after the fix and show both outputs.
- A production rollback is a different decision from removing failed-attempt code. The owner's default is to fix forward, and this skill does not cover rollbacks.
- If you cannot reach the evidence, say so, list what you checked, and send the user one batched request for everything you need.
