# Unattended run brief

Fill this in before the user leaves. Ask for every input on the "Collected now" list in one message, then write the brief.

## Collected now
- Inputs the run will need: <values, choices, accounts>. Secrets go into the environment by the user, never into the brief.
- Steps only the user can do: <list>. These run last; the agent keeps working on everything else first.
- Side systems the change can touch: <webhooks, schedules, queues, shared databases>. Check each before you start.

## Brief

```
Goal: <one deliverable, one paragraph>.
Branch and PR: <branch>, draft PR <link>. One branch and PR per repo.
Cadence: commit and push after each <phase or N commits>. Check CI every <N> commits.

Authorized:
- Edit, build and test inside <repos or folders>.
- Push to <branch> and redeploy its preview.
- Spawn sub-agents on <model and effort the user named>.

Forbidden:
- Merging, deploying to production, or pushing to default or shared branches.
- Writing or deleting production or shared data. Use dry-run mode against shared databases.
- New spend beyond <cap>, new services, new dependencies without a stated reason.
- Asking questions or waiting for confirmation. Nobody will answer.

Loop: implement, self-review, commit and push, wait for CI, fix red checks, read PR comments and fix real ones, review again. Repeat until the review finds nothing.

On a decision: pick the reversible option, write it as one line under "Decisions" in the PR description, continue.
On a blocker only the user can clear: write it under "Needs you", then continue with work that does not depend on it.
On two failed fixes for the same thing: stop that line of work, write what you tried, and move on.
Stop when: <done criteria> or <time or spend limit>.

Finish with: PR link, what was verified and how, what was not, the Decisions list, the Needs-you list. Do not merge.
```

## Overnight checks

If the run includes checks over time, write the check plan first: what to watch, what counts as a problem, what not to touch, and when the check deletes itself. Schedule each promised check in the same turn you promise it.
