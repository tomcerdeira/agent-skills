# Orchestration round

Open this when you run two or more child lanes at once, or one child for longer than a single turn.

## Before you spawn

1. Read the current branches and open PRs in each repo the work touches, and recent commits on the default branch. Another agent may already be on it.
2. Make one parent work branch and one PR per repo. List the lanes, the files each lane may write, and which lanes depend on others.
3. Write one brief per lane from `assets/subagent-brief.md`. Larger lanes get their own handoff doc; the brief then points to it by full path.
4. Use the model and effort the user named. Smoke-probe an unfamiliar model id with a one-line prompt before the first real dispatch.

## Status line

Post at each state change (a lane starts, returns, fails, or gets reassigned) and at least every 30 minutes. One block, no prose:

```
Goal: <one line>
Lane A <task>: done | in progress 60% | blocked on <thing>
Lane B <task>: ...
Waiting on: <CI run / child / deploy>, where it runs, expected end <time>
Needs you: <nothing> or <the one login, secret or approval>
```

If you promise a later check, set the timer or background wait in the same turn. Never end a turn with "I'll check back" and nothing scheduled.

## When a lane drifts or stalls

- No output past the expected time, or work outside its files: send a tighter brief with exact files, steps and a stop condition.
- Empty output: treat it as a failure. Retry once on a known-good model and note the switch.
- Second drift: stop the lane and take it over yourself.
- Never send a duplicate assignment. Before retrying a send that timed out, check whether the first one arrived.

## Review loop

1. Read the child's diff line by line. Check each file:line claim at that line.
2. Run a fresh reviewer from `assets/review-brief.md` on risky diffs. Give it the diff and the intent, not your opinion.
3. Turn findings into one precise fix prompt for the same implementer on the same branch.
4. Re-review only the fixes. Stop when the reviewer returns no findings.
5. Gate on green CI and no open review threads.
6. Run the end-to-end check yourself, then return one or two PR links. Do not merge.

## Testing a prompt or skill

To test a brief, a context file or a skill, run it through a fresh sub-agent with no other context. Read that run for confusion, missing context and wasted steps, then fix the input and run it again.
