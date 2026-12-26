---
name: soak-check
description: Check production health some hours after a deploy by comparing errors after the deploy with a baseline window before it. Read-only. Reports All clear, Watch, or Action needed, with numbers. Can schedule itself for 2h and 24h after a deploy. Use when the user says "N hours went by, check again", "soak check", "is prod still ok after the deploy", or after ship-pr verifies a production deploy.
---

# Soak check

The user used to be the cron for this. This skill replaces that. It changes nothing in production or in any repo.

## Inputs

Resolve each before querying. Never guess an id.

- **Deploy.** Deployment id, its project, and its exact ready time in UTC. From a PR: take the merge SHA from `gh pr view <n> --json mergeCommit`, then find the production deployment built from that commit. `ship-pr` Phase 4 says how, per kind of repo. A merge that never deployed is the first finding. Report it and stop.
- **Projects.** Every production project the merge touched. A monorepo merge can deploy several, for example API, agent, and worker. Check each one.
- **What changed.** Read the PR title and diff summary. List the 2 to 5 error strings, routes, or jobs that this change could break. These are the watch list.

## Windows

- **After:** deploy ready time until now.
- **Baseline:** the same length of time just before the deploy. If that is under 2 hours, also compare with the same hours one day earlier. Busy and quiet hours differ, so a raw count with no baseline is not a finding.
- **Retention.** Resolve every window to exact UTC times once, before the first query. If a baseline window starts before the oldest time the log provider keeps, use the oldest window it allows and say in the report that the baseline is shorter.

## Checks

1. **Runtime errors.** Vercel `get_runtime_errors` for each project, both windows. Group by message. For each group give the count before, the count after, and first-seen. A group with zero before and any after is new.
2. **Watch list.** Search logs for each watch-list string, both windows. Use the log and metric store the repo's `AGENTS.md` or the user's instructions name. Never print its token. Prefer span or metric counts over log-line counts. Vercel keeps at most 256 log lines per request, so busy requests undercount. To read every Vercel request log of a window, run this skill's `scripts/vercel-logs <project> <since> <until> --scope <team> > logs.jsonl`. It is read-only and reads busy windows in parallel. Do not write your own pager. Exit 1 means the result is not complete.
3. **Proof of traffic.** Show that the changed code ran after the deploy: requests on the changed route, or runs of the changed job. No traffic means the change is unproven. Say so. Do not report All clear.
4. **Freshness.** Confirm the live alias still points at this deployment or a newer one. A rollback or a newer deploy changes what the numbers mean.

When the log provider rejects a window as outside the plan's retention, do not send that call again. Note the rejected window. If the window the error offers still covers the event, use it. Otherwise query the team's log or metrics store. If no source has the data, say in the report that the logs for that window are gone, and give the verdict from what remains.

When a result is saved to a file because it is large, grep it. Do not read it whole.

## Verdict

- **All clear.** No new error group, watch list flat or down, traffic proven.
- **Watch.** A new group under 10 events, or a rise under 2x, or traffic not yet proven.
- **Action needed.** A new group of 10 or more, a rise of 2x or more, or any error on the watch list that was zero before.

## Report

First line: the verdict and the deploy, for example `Watch: api dpl_x, 3h after deploy`. Then one bullet per new or changed error group or watch-list item, with before and after numbers. Then what the user should do, if anything. On Action needed, send a push notification with the first line if your environment supports it.

## Schedule mode

With `schedule`, do not run the checks now. Create two one-time scheduled tasks, at deploy time plus 2 hours and plus 24 hours. In T3 Code, create them with `schedule_task`. Schedule only. Do not run the prompt now. Each task prompt must stand alone: repo, PR, merge SHA, deployment id, project ids, deploy ready time in UTC, the watch list, and "run the soak-check skill, read-only". Name them `soak-<repo>-<pr>-2h` and `soak-<repo>-<pr>-24h`. Report both fire times in the user's local time.
