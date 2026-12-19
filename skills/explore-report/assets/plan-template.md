# Plan: <short title>

Status: draft | reviewed | approved | in progress | done
Build starts only after the owner says go. Tick each box as you finish it.

## Request (verbatim)

> <Paste the ticket text and relevant thread replies, or the user's message, unedited.>

Source: <ticket id or link, or "chat message, <date>">

## Goal

<One or two sentences: the core need, in plain words.>

## Scope

- <What this plan changes.>

## Non-goals

- <What this plan does not change, including parked ideas.>

## Behaviors that must not change

- [ ] <Something the current code does that must still work after the change.>

## Current system

- Findings report: <absolute or repo-relative path>
- Read on: <default branch name> at <commit SHA>
- `<path:line>`: <its role in this change>

## Reuse

| Need | Existing piece | Path | How it is reused |
|---|---|---|---|
| <need> | <name> | `<path>` | <as is, or extended with an optional parameter> |

Searched and found nothing for: <terms and folders searched>

## Phases

### Phase 1: <name>

Repo: <repo>. Branch: `<branch>`. PR: <one PR per repo; same PR for all phases unless a reason is stated>.

- [ ] <One direct action with the exact file path.>
- [ ] <Agent instruction file update, if this phase adds a convention or helper.>
- [ ] Verify: <command, test or flow, and the expected result>
- [ ] Commit and push: `<type>: <message>`

### Phase 2: <name>

- [ ] ...

## Docs and agent instruction files

- [ ] `<AGENTS.md or equivalent>`: add <rule> with <example>. Remove <statement now wrong>.
- [ ] `<other doc>`: <change>, or "none".

## Closing gates

Copy these unedited into every plan.

- [ ] Build passes.
- [ ] Lint and typecheck are clean.
- [ ] All existing tests pass. New tests only where a break costs money, security or data.
- [ ] No regressions: each item under "Behaviors that must not change" is checked.
- [ ] No business logic changed outside the scope.
- [ ] No duplicate code: new code reuses existing pieces, and nothing this change made unused is left behind.
- [ ] Docs and agent instruction files describe every new rule, in the same change.

## Open questions

1. <Question in one sentence.>
   a) <Option and its cost.>
   b) <Option and its cost.>
   Pick: <a or b>, because <one line>. The other loses because <one line>.

## Decisions taken

- <Low-stakes choice made without asking, and why.>

## Review log

- Pass 1: <what changed>
- Pass 2: <what changed, or "nothing">
