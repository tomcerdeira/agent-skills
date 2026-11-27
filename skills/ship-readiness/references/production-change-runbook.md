# Production change runbook

Use this for a cutover, an infrastructure apply, an env change on production, a migration on a live system, a platform move, or an incident fix that changes production. Do every reversible step early, so that the irreversible step is one short, calm action that the owner approves on its own.

Data backfills and repairs belong to `safe-data-change`. Proving the change works in the real flow belongs to `prove-it-works`.

## Which steps need the owner's go

| Step | Go needed? |
|---|---|
| Reading live state, plans, diffs, logs and dashboards | No |
| Preparing a branch, a PR, a plan file, a preview or staging run | No, within the git level the owner set |
| A dry run or a plan command with no apply | No |
| The apply, the cutover, the env write on production, the migration run, a deploy to production | Yes, a go for that step after the owner has seen the plan |
| A package publish | The owner usually runs this personally. Prepare the release and hand over the command |
| Contacting a vendor or a customer | Yes. Use dashboards, CLIs and API tools before support |
| Deleting the old path after the cutover | Yes, as a separate go after the soak |

A handoff note, a ticket or an earlier go for prep is evidence, not a go for the irreversible step. Unattended, stop before that step and list it as waiting for the owner.

## Steps

1. Read the current state from the live system or the operator log. The work may be done already, or half done. Write what you read into the plan file.
2. Collect every open question in one numbered list and ask once. Do not drip questions during the pass.
3. Edit the change at its source of truth. Pull the values the deployment uses now and edit those. Never apply from a stale local copy, and never patch a live resource directly when infrastructure code owns it, because the next apply overwrites the patch. Check whether CI already applies infrastructure before you run an apply by hand.
4. Scope it to the feature. Touch only the resources and env vars this change needs. "Sync the env vars" means the ones for this feature, not all of them.
5. Run a plan or a diff. Confirm it shows only the intended rows. Any unexpected row stops the pass until you can explain it.
6. Do the rest of the reversible prep: a preview or staging run, a tested kill switch, the ship order for coupled services (backend before a client that depends on it), and a window picked from the cron schedule and from when people can watch.
7. For a migration on a live database: confirm the target with a query such as `select current_database()` through the same tool that will run the migration. Test the migration on a disposable branch or copy first. Keep it to DDL that finishes in seconds, and leave big backfills to `safe-data-change`. Check the newest migration number on the default branch and renumber yours if it moved.
8. Fill in [../assets/production-change-plan.md](../assets/production-change-plan.md) and show it to the owner.
9. Ask for the go in one message: the exact commands, what changes, the stop conditions, and the rollback. Wait for the owner's words. Quote them in the plan file.
10. Run the steps one at a time. After each, run its read-back check before the next step.
11. Verify the result. Read the value back from what the running system reads, not from the file you edited. After an env change, redeploy before you test. Send a real request through the changed path; a health endpoint is not enough. Compare errors with a window of the same length before the change.
12. Keep the old path frozen as the rollback. Delete it in a separate step, with its own go, once the evidence shows the new path holds. Name that evidence instead of a calendar wait.
13. Remove temporary previews, database branches and scheduled checks you created.

## Rollouts that replace a pipeline or service

Roll out in stages: routing off, then an allowlist, then a capped percentage, then everyone. Test that the kill switch stops new work before the first stage. Match the care to the blast radius. The owner shipped a low-traffic feature with a working rollback straight to production, and wanted stages for a pipeline replacement.

## When something fails

- If the owner is watching, stop, debug and fix forward. Raise rollback only when real users are hurt and no quick fix exists.
- The owner once refused an automatic rollback during a cutover the owner was watching. That choice fit that moment. It is not a general ban, so do not put it in monitor prompts as a standing rule.
- Unattended, follow the stop conditions in the plan file and report. Do not improvise a new production step.

## Common failures

1. Over-scoped changes: every env var synced, the live task patched instead of the infrastructure code, an apply run from a stale local file. About 10 cases.
2. Production writes, deploys or publishes before a go.
3. A change verified against the file you edited, not against what the running deployment reads.
4. Temporary previews, database branches and scheduled checks left behind. About 12 requests to clean them up.
