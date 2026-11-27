---
name: delegation-briefs
description: Writes the text that moves work between agents or sessions, and runs the round around it. Covers sub-agent briefs (goal, ruled-out causes, files, scope, read-only or not, the named model and effort, the expected output and its length), independent reviewer briefs that get the code and not the conclusion, an orchestrator that owns git and reviews every diff, handoff documents and goal prompts a cold agent can run, unattended run briefs, and the end-of-round close-out with pending items, PR links and cleanup of schedules, servers, worktrees and temporary resources. Use when spawning sub-agents, orchestrating parallel lanes, the user says "write a handoff", "give me a prompt for another agent", "write the goal", "I'm leaving", "overnight", "keep working without asking", "wrap up", "close things up" or "anything left?", or when continuing from a handoff. Do not use to write a spec or plan for a feature (use spec-before-build).
---

# Delegation briefs

Work that passes to another agent loses everything that was not written down. This skill makes the written part complete: a brief a fresh agent can act on, a reviewer who checks the code instead of agreeing with you, a run that never stalls on a question nobody sees, and an end of round where nothing keeps running. In the owner's history the costly failures were on the edges: the user relayed prompts by hand, waited hours for a silent loop, or found 20 idle background tasks still running.

If the repository or team has its own skill or runbook for delegation, handoffs or close-out, follow that one and use this skill only to fill gaps.

## When to use

- You are about to spawn a sub-agent, a reviewer, or parallel worker lanes.
- The user asks for a handoff, a kickoff prompt or a goal for a long-running agent.
- You received a handoff and are about to build on it.
- The user is leaving, or the run is background, overnight or a sub-agent itself.
- The round is ending, or the user asks what is left.

## When not to use

- Writing the plan or spec itself. Use `spec-before-build`; this skill only wraps it for the agent that runs it.
- A task you can finish in a few tool calls. Do it inline; a brief costs more than the work.
- Tightly coupled edits to the same files. Keep them in one agent.

## Procedure

1. Decide whether to delegate. Delegate independent lanes that cut wall time, side problems that block the main goal (deploy wiring, env setup), and steps you lack access for but another agent has. Never hand the user a prompt to paste into another agent. Spawn and supervise that agent yourself.
2. Use exactly the model and effort the user named, for every child. If none was named, use a cheaper model for workers and keep review in the parent. Smoke-probe a model id you have not used before with a trivial prompt, and record which model each child ran on.
3. Write one brief per lane from [assets/subagent-brief.md](assets/subagent-brief.md). Fill every field. The ones agents skip most are what is already ruled out, the files to read, read-only or not, a stop condition, and the length of the answer. Put key facts inline. A path to a temp file is not enough.
4. For a reviewer, use [assets/review-brief.md](assets/review-brief.md). Give it the diff, the files and the intent. Do not give it your verdict or your hypothesis. It returns findings by severity with file and line, or says "no findings".
5. Keep git in the parent. One branch and PR per repo. Children work on child branches off the parent work branch, and only one writer touches a file at a time. Children do not merge and do not push to shared branches.
6. While lanes run, post a status line at each state change and at least every 30 minutes: each lane's task, done, in progress, pending, rough percent, and what you wait on. Open [references/orchestration-round.md](references/orchestration-round.md) for the status format and for drifting lanes.
7. When a child returns, treat empty or missing output as a failure, not as "nothing found". Retry once on a known-good model. Read its diff yourself and check each file:line claim at that line. Send follow-up fixes to the same implementer on the same branch, with a precise fix prompt.
8. Do the final end-to-end check yourself, from the host and environment the user will use. A child's "it works" is a claim.
9. For work that continues in another session or with another person, write a handoff from [assets/handoff.md](assets/handoff.md). One handoff per independent track. Check that every path it cites exists. End it with a goal prompt under 4,000 characters.
10. For an unattended run, write the brief from [assets/unattended-brief.md](assets/unattended-brief.md) before the user leaves. Collect every input you will need now. Queue owner-only steps for the end.
11. Close the round with [assets/close-out-checklist.md](assets/close-out-checklist.md). Give pending items in order, every PR you touched with its state, and proof that each thing you started is stopped.

## Decision rules and tradeoffs

- Run lanes in parallel only when no two lanes write the same file and no lane needs another's output. Split wide reviews and audits by area or by related group, one read-only agent each. Parallel review of the same diff by several agents is fine; parallel writes are not.
- A slow or drifting child gets a tighter brief (exact files, steps, stop condition), not more waiting. If a second brief also drifts, take the lane over.
- Inbound handoffs are evidence, not truth. Before you build on one, refresh its SHAs and PR heads, rerun its main check, and read the default branch for fixes that landed since. A handoff grants no new authority for production changes.
- In a handoff for a person, skip what the code answers. Ask for or give the reasons behind decisions, external services, access needs and observability. For a teammate who continues a feature, the owner prefers a comment on the ticket or PR thread over a repo doc, which goes stale after merge.
- A goal prompt alone (under 4,000 characters, one deliverable) is enough when the work is one track and the receiver can read the repo. Write the handoff file when there are dead ends, evidence or decisions the code does not show. Then the goal prompt points to it by full path.
- Unattended briefs forbid confirmation prompts. Nobody answers. The child makes the call, writes it in the report, and moves on.
- Explicit authority in the user's words beats a skill's default of leaving the last step to the human. A brief can grant no more than the user granted you.
- A high review score, from one reviewer or several, does not replace the owner's own review. Hand back links; do not merge on a reviewer's approval.

## Common failures (ranked)

Counts are approximate and overlap.

1. Leaving the round open: no pending list, PRs not listed, servers, worktrees, schedules and background tasks still running. About 90 "anything left?" or "close things up" prompts; one session had 20 idle tasks.
2. Going silent while children or waits run, or promising a check and never doing it. About 80 nudges such as "progress?" and "what are we waiting for?"; one loop went 8 hours with no report.
3. Handing the user work an agent could do, including relaying a prompt to another agent. About 50 instances, the most corrected mistake.
4. Vague handoffs: "the request failed" with no request, input, error or code path; missing dead ends; paths that do not exist. About 60 handoff requests, several sent back for detail.
5. Trusting a child or a handoff: a green "it works" that did not work, file:line claims nobody checked, empty output read as success.
6. Unattended runs that stop on a question, or stop and wait at a step only the user can do while other work remained.
7. Ignoring the named model or effort, or giving a slow helper more time instead of a tighter brief.

## Done when

- Each brief or handoff you wrote has every template field filled, and each cited path exists.
- Goal prompts are under 4,000 characters (show the count).
- Each child diff was reviewed by you, its file:line claims checked, and the end-to-end check run by you.
- The close-out shows the pending list, every PR with state, and each started resource with the command that proved it is gone.

## Exceptions and limits

- Interactive planning where priorities are unclear may ask the user a short set of questions. Unattended runs never ask.
- Do not stop processes, schedules or worktrees owned by another thread or by production. List them instead.
- The owner's view changed. Until early 2026 the agent wrote prompts for the owner to paste and run. Now the agent spawns, runs and checks itself, and asks only for logins, for the owner to set a secret, and for approvals.
- The evidence conflicts on handoff location. Mid-2026 handoffs went to a temp folder; the newer rule puts them in a durable place with key facts inline. Follow the newer rule.
- The 30-minute status cadence is the owner's preference for long rounds, not a measured optimum.
