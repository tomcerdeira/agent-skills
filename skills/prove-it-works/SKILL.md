---
name: prove-it-works
description: Proves a change works before the agent says "done", "fixed" or "works", and again after it ships. Confirms the environment runs the new commit and is wired to the matching backend, drives the real flow itself with the user's exact failing case, checks stored data and sibling paths, stays read-only on live data, compares against production when behavior or speed matters, and hands over ordered test steps with links. After a production deploy it confirms the live version holds the change, exercises it once, and rechecks real metrics against a baseline at about 2 and 24 hours. Use when about to report a change as done, when the user says "try it yourself", "test it out", "check the preview", "did you verify it", "is it deployed", "N hours went by, check again", or right after a merge ships. Do not use it to find why something fails, which is root-cause-debugging, or to write the pre-merge confidence and rollback report, which is ship-readiness.
---

# Prove it works

This skill turns "should work now" into evidence. The agent proves the environment runs its code, drives the real flow as a user or caller would, and reports what it saw and what it did not check. The most common failure in the owner's history is a done claim with nothing run behind it. Each one cost the owner a manual test round, and one record counts three to six correction rounds per false claim.

If the repository or team has its own verification skill or runbook, follow that one and use this skill only to fill gaps.

## When to use

- Before any message that says done, fixed, works, ready or shipped for a change a user or caller can see. That covers UI, API responses, CLI output, jobs, data writes, tracking events and agent behavior.
- When the user asks you to try a change, check a preview, or confirm a deploy.
- After a production deploy, and when the user comes back hours later to ask how it went.

## When not to use

- The driven flow fails and the cause is unclear. Switch to `root-cause-debugging`.
- The pre-merge report with confidence, rollback and risks. Use `ship-readiness`.
- Docs-only edits. A refactor with no runtime effect still needs build and tests, but no driven flow.

## Procedure

1. Write down the behavior that changed, who sees it, and the user's exact failing case: the URL, account, record, input or command they reported. That case is your first test.
2. Classify every planned test step as read-only or writing, and say so before you start. On live data, run the read-only steps yourself. Run writing steps only on test data, a test account or an isolated database branch, or after the user approves. Never send email, webhooks or messages to real customers. Send any outbound test only to an account or endpoint the user controls.
3. Run build, lint and tests for every package you touched. Fix new errors and warnings, rerun until clean, and list pre-existing failures apart from new ones.
4. Prove the target environment runs your commit:
   - The deployment commit equals your head, and the server or process started after that commit. A worker or job that started earlier still runs old code.
   - The alias or preview URL you will use was created recently. An alias can point at a stale deployment.
   - Uncommitted or unpushed changes are not on any preview.
   - Read changed config back from the running deployment. Redeploy after env changes, because a running deployment keeps the old values.
   - For work across services, list the commit each service runs. Send one real request through the frontend and confirm it reaches the backend preview of the same work, not production.
5. Drive the real flow yourself. Do not hand the first test to the user.
   - UI: a real browser, a tab of your own, at the exact URL. Then open [references/ui-done-check.md](references/ui-done-check.md) and run it.
   - API: a real request with real auth through the feature route. For auth changes, send one request with credentials and one without.
   - CLI or binary: one real bounded run on a real input. A version or help call proves nothing.
   - Job or schedule: trigger it once, then check that stored data advanced.
   - Data write: read records written after the deploy time and confirm the new field or shape is there.
   - Tracking event: do the action, then find the event with its properties in the analytics store.
   - Agent or LLM feature: run a fixed set of real prompts, with the happy path and inputs that should break it, and read the run trace.
6. Read past the screen. Collect console errors, failed network requests and server logs for your request, and query the stored rows the flow wrote. A page that looks fine can hide a 500.
7. Check the sibling paths. Test every other entry point that creates or shows the same object, page two of any list, other routes that read the same data, each mode or variant the change touches, and a reload. Confirm the filter, option or flag reaches the backend query, not only the UI.
8. When behavior or speed matters, compare against production. Run the same steps or the same fixed inputs on both, side by side. For a speed or cost change, time each step before and after, and treat any output difference as a regression even when the new path is faster.
9. Report and hand over. Say what you ran and what you saw, with numbers, ids, screenshots or response bodies. Name what you did not verify. If the user must test something, give an ordered list of steps with the exact link for each, the input to use, what success looks like, and what they should see in production after the merge.

## After a production deploy

10. Confirm the live version serves the merge commit. If a newer deploy superseded it or the deploy run was cancelled, say so. A green CI "deployed" message is not proof.
11. Exercise the change once in production, read-only. If organic traffic may never reach the new path, run one controlled real test, confirm the result, and put every setting back.
12. Open [references/post-deploy-recheck.md](references/post-deploy-recheck.md). Take the baseline now, run the first comparison, and schedule the rechecks it describes. Do not push the next change to the same system until this one is verified.
13. After the last recheck, delete the scheduled checks and the temporary resources made for this work, and list anything that remains.

When the user returns hours later to ask how it went, redo step 10, then open the recheck reference and read the whole window since the deploy.

## Decision rules and tradeoffs

- A health or readiness endpoint, a build, CI status or a passing unit test is never proof. Health routes skip auth, secrets and downstream services. The owner saw five cases where health was green and the feature route returned 401 or 500.
- When the user's credentials are needed, ask them to sign in once in your browser, then continue alone. Never type their password. Until about 2025-09 the owner tested by hand; since 2026-08 a driven flow is the written rule, and an older "no need to spin up a browser" instruction no longer applies.
- On pages backed by live data, look and scroll. If you must click, click only an element reference you checked first. A wrong click on live data once wrote real rows. This read-only rule was added on top of drive-it-yourself in 2026-11; the newer rule wins.
- Read production data only with the user's approval, and keep preview writes in an isolated store.
- Harmless test messages may go to existing internal channels and endpoints. Do not create new infrastructure just for a test. Customer endpoints are never a test target.
- Before you enable an email or notification for real users, send one to the user's own address so they see the real rendering.
- Scheduling a check is not checking. Check once now, then schedule.
- If the preview is broken, fixing it is part of the task.

## Common failures (ranked)

Counts are approximate and overlap across sources.

1. A done or fixed claim with nothing run behind it. More than 100 mentions.
2. Handing verification back to the user: asking for console logs, asking them to click, or asking them to send a request the agent could send. About 40.
3. Testing a stale or unwired environment: an old alias, a frontend preview wired to the production backend, a stale tab, an uncommitted change. About 20 in the verification evidence, and about 50 asks for a correctly wired preview in the infrastructure evidence.
4. Scheduled checks and temporary preview resources left behind after the ship. About 12 asks.
5. Testing a synthetic case instead of the user's exact failing case, or only the first entry path. About 9.
6. A speed or cost change reported with no numbers, or faster with different results. About 6.
7. Test writes or outbound sends that reach live data or real customers. 6 records.
8. Trusting a health check, a CI message or a sample webhook as proof of a working route. 5 cases.
9. A scheduled check reported as if it had run. 2 to 3, all recent.

## Done when

The report shows:

- The commit each tested environment runs and how you confirmed it.
- The user's exact case passing in the real flow, with the evidence you saw.
- The sibling paths you tested and the result of each.
- Build, lint and test results for every touched package.
- The before and after comparison with numbers, when step 8 applied.
- A list of what you did not verify, or "nothing".
- After a deploy: the live commit, the production check, the first recheck result and the times of the scheduled rechecks. After the last recheck, confirmation that the scheduled checks and temporary resources are gone.

## Exceptions and limits

- If you cannot run the flow at all, say so first. Then give a ranked list of 5 to 10 checks with links that decide whether the change is safe.
- Some test browsers throttle frames and cannot show an animation. Verify the wiring another way, then ask the user to watch it in a real browser.
- This skill does not set a test coverage number. The owner's evidence on coverage is unresolved.
