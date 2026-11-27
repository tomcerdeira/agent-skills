# Merge risk report

Fill in one block per PR. Write it before you ask to merge, without being asked. Replace every `<...>`. If a line does not apply, write "none" and the reason. Do not delete the line.

## PR <number or link>: <title>

- Head commit: `<sha>`. Base: `<branch>`.
- What it changes, in two lines: <...>

### Confidence: <N>%

Why this number, in one or two sentences: <...>
Checks that would raise it, and whether you ran them: <...>

### What could regress, worst first

| Risk | Severity | Where it would show (page, endpoint, job, log query) | Checked how |
|---|---|---|---|
| <...> | high / medium / low | <...> | <test, preview run, real-data comparison, or "not checked"> |

### Worst case

- The worst thing that could break: <...>
- Who it hits, and how many: <...>
- How fast you would notice, and from what signal: <...>

### Tested

Each line names the evidence: a command and its result, a preview run with its link, or old and new output on real data.

- <...>

### Not tested

Each line gives the reason and the risk it leaves.

- <...>

### Data and consumers

- Old records still load and display: <yes, how you checked / no / not applicable>
- New fields: default for existing rows: <...>
- Migrations, env vars or manual steps the merge needs, in order: <...>
- Other repos, services or jobs that read or write the changed data or API: <...>

### UI or style change

<none / what changed, and on which screens and widths>

### Rollback

- How: <revert the squash commit / redeploy the previous build / other>
- What a revert does not undo (data written, migrations applied, messages sent): <...>
- Time to roll back: <...>

### After merge

- What the owner should see in production, and where: <...>
- Manual checks, in order, each with its exact link, input and expected result:
  1. <...>
- Follow-ups that do not block this merge: <...>

### Cost of not merging

<what stays broken or slow, or "nothing urgent">

### Verdict

<Ready to merge / Not ready: what must happen first>. Merging still needs the owner's go.
