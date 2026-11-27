# Production change plan

Save this filled in next to the work (a file in the PR or a scratch doc), and show it to the owner before you ask for the go. Replace every `<...>`.

## Goal

<one sentence: what changes in production and why>

## Current state

- Read from: <live system, CLI output, dashboard, operator log>, at <time>.
- What it shows: <...>
- Already done, partly done, or not started: <...>

## Open questions (answered before prep)

1. <question>: <answer and who gave it>

## Changes

| Resource or variable | From | To | Source of truth (file, IaC module, platform setting) |
|---|---|---|---|
| <...> | <...> | <...> | <...> |

Plan or diff output, trimmed to the changed lines: <paste or link>. It shows only the rows above: <yes / no, and why>.

## Reversible prep (done before the go)

- [ ] Values pulled from the live system and edited there, not from a local copy.
- [ ] Change verified on a preview or staging target: <link and result>
- [ ] Kill switch or routing switch tested: <how>
- [ ] Coupled services and ship order: <backend first, then client, ...>
- [ ] Window: <time>, chosen because <cron schedule, traffic, who can watch>

## Steps after the go

| # | Command or action | Expected result | Read-back check |
|---|---|---|---|
| 1 | <...> | <...> | <...> |

## Stop conditions

Stop and report if any of these happen: <error rate above X, a step output differs from expected, a read-back shows the old value, ...>

## On failure

- Fix forward plan: <...>
- Rollback, and what it does not undo: <...>

## Go

- Asked at: <time>. Go given: "<quote the owner's words>" at <time>.

## Verification after

- Read-back from what the running system reads: <result>
- Real request through the changed path: <request and result>
- Errors compared with the window before: <numbers>
- Old path kept frozen until: <evidence that ends the soak>
