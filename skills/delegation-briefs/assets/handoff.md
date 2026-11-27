# Handoff: <track name>

Written <date> from <repo> at <commit SHA>. One track per handoff.

## Goal
<The outcome and the exact original request or ticket text, quoted.>

## Current state
- Branch and PR: <name, link, head SHA, CI state>
- Done: <items, each with how it was verified>
- Not done: <items>
- Stale or historical: <anything that was true earlier and may not be now, with what to re-check>

## The problem in concrete terms
<The exact request, input, error text and code path. "The request failed" is not enough: say which request, with which input, returned what.>
Wrong example: <real input and wrong output>
Right looks like: <expected output>

## Evidence
- <log line, query result or measurement, with where it came from>

## What worked, what did not, and why
- Worked: <approach>: <evidence>
- Failed: <approach>: <why it failed, so nobody retries it>

## Decisions taken
- <decision>: <reason>. <who decided, if it was the owner>

## Commands
<Exact commands to build, test, reproduce and verify, with any special flags or env setup. No secret values.>

## Files
<Full paths to every supporting doc and key source file. Check each exists before sending.>

## Done when
<Checkable completion criteria.>

## Access needed
<Logins, roles or tools the receiver needs. Name them; never paste secrets.>

## Open questions
<Only questions the code cannot answer.>

---

## Goal prompt (under 4,000 characters)

```
Goal: <one deliverable>.
Read first: <full path to this handoff>, then <other docs>.
Work on a new branch <name> off <base> and open one draft PR. Do not merge.
Re-check this handoff's "Current state" before you build on it; it may be stale.
Loop: implement, run <checks>, commit and push, wait for CI, fix red checks and review comments, review your own diff, repeat until clean.
Limits: <what not to touch: production, shared branches, other teams' PRs, spend>.
Never ask questions. Decide, note each decision in the PR description, and continue.
Finish with: the PR link, what you verified, what you did not, and any step only the owner can do.
```

Count the characters before sending. Over 4,000 means the facts belong in the handoff file, not the prompt.
