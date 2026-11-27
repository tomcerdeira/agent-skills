# Close-out checklist

Run at the end of a round, before a usage limit, or when the user says "wrap up", "close things up" or "anything left?". Do not answer "nothing else" until every line below is checked.

## 1. Pending items
Ordered by what to act on first. Mark each one that needs the user.

```
1. <item> (needs you: <the exact login, approval or decision>)
2. <item>
```

## 2. Every PR touched this round
```
<repo> #<n> <title>: <draft | ready | approved | merged>, CI <green | red | none>, preview <link or none>
```
A draft PR has no checks. An empty check list is not green.

## 3. State left where the next session will find it
- [ ] A state comment on each open PR: done, pending, next steps.
- [ ] Findings or decisions in a durable file or ticket comment, not only in chat or a temp folder.
- [ ] If work continues elsewhere, a handoff from the Write mode of this skill.

## 4. Cleanup, each with proof
List everything you started this round. For each, stop or delete it, then run the command that shows it is gone.

| Started | Stopped or deleted | Proof |
|---|---|---|
| Local dev servers and watchers | | process list shows none on the port |
| Background tasks and sub-agents | | task list shows none running |
| Scheduled checks, loops, cron jobs, monitors | | schedule list shows none |
| Sandboxes, preview deployments, temporary databases or branches | | provider list shows them gone |
| Worktrees | | `git worktree list` |
| Local and remote branches that merged | | `git branch -a` |
| Temporary files, test accounts, test data | | listing or query |

- Leave anything another thread or production owns. List it instead and say why you kept it.
- When the operation covered a list of items, confirm each item by name and name any you skipped.

## 5. Next improvements
A short numbered list with one pick, so the user can reply "do 1 and 3". Do not start them until the user picks.
