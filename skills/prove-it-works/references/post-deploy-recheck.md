# Post-deploy recheck

Open this at step 12, after the live version is confirmed and the change was exercised once in production. It covers the baseline, the comparison, the scheduled rechecks and their removal.

## Pick what to measure

Write these down before you look at any numbers:

- The metric the change targets, for example error rate on one route, p95 latency, retries per run, cost per day, or rows written by a job.
- Errors and latency for the services the change touched.
- Cost, when the change touches paid calls or compute. Report it in the unit the vendor bills, in money per day.
- The deploy time, and the time any restart warm-up ended.

## Windows

- Compare windows of equal length before and after the deploy.
- When load changes over the day, also compare with the same clock hours one day earlier.
- Leave the warm-up after a restart out of the after window.
- Count organic traffic only. Exclude your own probes, test accounts and dev traffic, and give the sample size of each window.
- Count operations with span or request metrics where you can. Platforms can drop log lines past a per-request cap, so a log count undercounts busy requests.
- If the deployment that produced a signal does not match the merge commit, label the result partial coverage. Read the deployment from the host or deployment id on the signal, not from a commit tag.

## Read the result

- Sort every error into one of three groups: new since the deploy and tied to the change, present before the deploy at a similar rate, or unrelated to the change. Report each group with counts.
- For a data-path change, check that the scheduled jobs ran, that real outputs carry the fixed field, and that nothing new broke. Report counts.
- When the user asks before the window ends, give an interim verdict from the data so far. State its confidence and what the rest of the window could still change.
- Never recommend a rollback from a snapshot of about 20 minutes. In one case an early snapshot pointed to a rollback that an hour of data contradicted. Since 2026-08 the owner prefers an early read with a stated confidence over waiting the full window, and the two rules fit together.

## Schedule the rechecks

The owner's default is one recheck about 2 hours after the deploy and one about 24 hours after. Fit the windows to the change: a small fix can use a shorter first window, and a cost or performance change also needs a check after a few days, once billing data shows the effect.

1. Create two one-time scheduled runs with whatever scheduler the harness offers. Give each one the deploy time, the commit, the metrics above, the baseline numbers and the findings file path.
2. If no scheduler is available, tell the user the two times and the exact request to send you at each one.
3. Each scheduled run is unattended, so it follows stricter rules than the check at ship time:
   - Read only. No writes, no manual job triggers, no config changes.
   - Never print secrets or env values.
   - Ask no questions. Make the call and note it in the result.
   - Append the result to one dated findings file, so each run builds on the last.
4. After the last recheck, delete the scheduled runs. List any scheduled check, temporary env var, preview alias or database branch that remains, and remove the ones made for this work.

When the user comes back after a gap and asks how it went, read the whole window since the deploy, not only the last hour.

## Report

Each recheck reports, in this order:

- Verdict: holding, unclear or regressed, with confidence.
- The live commit and whether it still matches the merge.
- The target metric before and after, with window lengths and sample sizes.
- Errors in the three groups above.
- Cost per day before and after, when relevant.
- What the data cannot prove yet.
- One recommended action, or "none".
