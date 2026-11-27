# Plan review passes

Open this at step 10 of the procedure. Run the passes in order on the plan file itself. After each pass, edit the file and add one line to its review log: the pass number and what changed. Stop after the first pass that changes nothing, or after pass 3.

## Pass 1: against the request

- [ ] Each sentence of the raw request maps to a phase step or a non-goal. Mark any sentence that maps to nothing.
- [ ] Each constraint the user gave in chat is in the file. A fresh agent will not see the chat.
- [ ] Look for missing subsystems the change touches but the plan skips: scheduled jobs, background workers, emails and notifications, permissions, migrations and backfills of existing records, admin tools, webhooks, caches, analytics events, other consumers of changed data, other repos.
- [ ] Each changed piece of data has its readers listed, and old stored records stay readable.
- [ ] "Behaviors that must not change" lists what the old code does today, item by item.

## Pass 2: cuts and consistency

- [ ] Remove each step that traces back to nothing in the request. Move nice-to-haves to non-goals.
- [ ] Remove planned caches, flags, shims, config knobs or fallbacks without a one-line reason.
- [ ] Each "create" step names the search that found nothing. If a search found something, switch the step to reuse.
- [ ] No two steps contradict each other. No step depends on a later phase.
- [ ] Each phase leaves the build green and can be pushed on its own.
- [ ] Each phase has a verification line: a command, a test or a flow to drive.
- [ ] If the plan removes something, grep the plan and the code for every variant of its name, and confirm zero leftover references.

## Pass 3: cold read

Read the file as an agent that has only this file.

- [ ] Each path exists. Check with `ls` or `git ls-files`, or mark it "new file".
- [ ] Each internal term is defined at first use. No "as discussed" or "the approach above".
- [ ] No notes about older versions of the plan.
- [ ] Each step is one direct action, written as a checkbox.
- [ ] The closing gates are present and unedited.
- [ ] Open questions stand alone: each has both options and their cost in the same item.

## Agent instruction file sync

Apply this to any phase that adds a convention, a shared helper, a new command or a changed rule.

- [ ] The same phase edits the repo's agent instruction file (AGENTS.md, or the file the repo uses). Name the file in the step.
- [ ] The new rule has a short example, such as the helper's import line or a two-line usage.
- [ ] Statements that the change makes wrong are removed or replaced, not left beside the new rule.
- [ ] Grep the docs for the old name or pattern.
- [ ] If an old and a new implementation both remain, the doc says which one is active.
- [ ] A doc cleanup removes more lines than it adds.
- [ ] When the user corrects a mistake during the work, write the general rule into that file and say where you wrote it.
