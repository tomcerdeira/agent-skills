---
name: handoff
description: Write a handoff document so a fresh agent can continue this work, or continue from a handoff document someone gives you. Use when the user says "write a handoff", "create a handoff for <person>", "one handoff per item", or opens a session with "read <path> and continue from it". Also use to close a session: "wrap up", "close things up", "anything left?".
---

# Handoff

Three modes. Pick by the request. A path to an existing handoff means continue. "Wrap up" or "anything left?" means close out. Anything else means write.

## Write

Save the document as `/tmp/handoff-<topic-slug>-<YYYY-MM-DD>.md`. Never save it inside a repository. When the user asks for one handoff per item, write one file per item and make each one stand alone.

The reader has none of this conversation. Write for that reader:

- **Goal.** What the next session must finish, and how to tell it is done.
- **State.** Repos, branches, worktree paths, PR links, preview links, and the head SHA of each branch.
- **Done so far.** What changed and how it was checked. Link commits and PRs. Do not paste diffs.
- **Next steps.** In order. Name files and commands.
- **Traps.** What already failed and why, so the next agent does not repeat it.
- **Do not touch.** Branches, files, and decisions the user already settled.
- **Suggested skills.** The skills the next agent should run, by name.
- **Source thread.** In T3 Code, add this thread's link. The next agent can open it with `t3_thread_read` when the document leaves a gap.

Point at other documents by path or URL. Do not copy plans, tickets, or reports that already exist. Leave out secrets, tokens, and connection strings. Name where to get them.

Reply with the absolute path and a one-line summary. If the user named a person, keep the text plain enough to paste to them.

## Continue

1. Read the whole handoff and every document it points at. If it names a T3 Code thread, read that thread with `t3_thread_read` before you answer anything about it.
2. Check that it is still true. Fetch the repos. Compare each branch head with the SHA in the handoff. Check each PR's state. A handoff is a snapshot, and the work may have moved.
3. Tell the user in a few lines what you will do, and what changed since the handoff was written.
4. Do the next steps. Run the suggested skills when they fit.

If the handoff conflicts with what the user now asks, the user wins. Say what you set aside.

## Close out

Run this at the end of a round, before a usage limit, or when the user asks what is left. Fill in [assets/close-out-checklist.md](assets/close-out-checklist.md) and reply with it.

- List pending items in order, and mark each one that needs the user.
- List every PR you touched with its state.
- Stop or delete everything you started (servers, background tasks, schedules, previews, worktrees, temporary data), and show the command that proves each is gone.
- Do not answer "nothing else" until every line of the checklist is checked.
