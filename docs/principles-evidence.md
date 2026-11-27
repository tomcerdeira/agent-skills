# Evidence for principles/core.md

This file is for maintainers. Each line backs one rule in `principles/core.md`, in the same order, keyed by the rule's first words. Read it before you add, cut or reword a rule.

How to read a line:
- Units are knowledge units mined from session logs. Counts are approximate, because one unit can stand for many messages and units from different slices overlap. "Seen about N" is the largest per-unit message count, never a sum.
- Classes: c1 explicit instruction, c2 repeated instruction, c3 accepted agent proposal with a reason, c4 inferred, c5 context-specific, c6 unverified agent text, c7 rejected or superseded habit.
- Reports: AC agents and communication, CA code and architecture, GS git and scope, VD verification and debugging, DA data, FE frontend, IN infrastructure, cost and security, LL LLM features. All live in `research/reports/synth-*.md` in the research workspace, not in this repo.
- Ranking: a rule made core.md when it held across most tasks, a capable agent gets it wrong by default, and the evidence was strong (many c1 or c2 units over months, or one costly incident with an explicit rule).

## Intro and precedence
- Precedence line: matches AC (explicit user authorization beats skill defaults, 2026-06 to 2026-11) and the house rule that repo instructions win over personal ones. Design choice, not mined.

## Hard constraints
- Merge, deploy, publish, push to default: GS P1 and D1 (12 units, 9 c1, 2025-12 to 2026-11, seen about 30 unwanted commits or pushes), GS P21 (7 units, wrong-target merges and a wrong-directory deploy), IN P12 (12 units, 8 c1, 2026-02 to 2026-11, publish handed to the owner). Evolution: direct push to main on solo repos was allowed 2026-05 to 2026-10; shared repos always used a branch and PR.
- Production data writes, drops, backups: DA P9 and D3 (8 units, seen about 7, 2024-10 to 2026-11), DA P12 (8 units), IN P12. Refinement 2026-10: no redundant manual snapshot when automatic backups cover the change.
- Send email, webhooks, messages or support requests: IN P23 (6 units, 4 c1, 2026-07 to 2026-11, test traffic once reached real clients), FE P16 and D9 (9 units plus a broadcast-test unit seen 5 times), IN P12 (no vendor support contact before using dashboards and CLIs).
- Add cost: IN P16 (8 units, 5 c1, 2025-10 to 2026-11, cost and cap before paid runs), IN P25 (6 units, reduce usage before a bigger plan, 2026-08 to 2026-11).
- Another person's branch, force-push, history, no-verify, git author: GS P10 (9 units, 6 c1, 2026-03 to 2026-08, one incident cost hours), GS P21 (author identity), GS P22 (never skip hooks).
- Secrets: IN P7 (3 owner rules, c1 and c2, 2025-10 to 2026-09, plus 9 related c3 to c5 units). Conflict: session behavior did not always match this rule; the stated rule wins (IN section 4).
- Interactive destructive prompt: DA negative item 21 (3 occurrences, 2026-03), DA P17.

## Working modes
- Mode rule and table as a whole: resolves AC (act, do not ask, push freely to feature branches) against GS (each git step needs its own go). AC P1, P2, D1 (about 45 units across P1 to P3, P15, P24, 2025-04 to 2026-11); GS P1, P2, D1 (19 units, 2025-12 to 2026-11); VD P20; FE D1 step 4 (local iteration, commit when told, seen 20+ times). Both reports read the owner's words as setting a mode per task; neither finds a fixed default. "Until the owner changes them" follows GS P1: an authorized chain runs to the end, so a status question does not end it.
- Explore row: AC P1 (10 units, about 35 instances, 2026-04 to 2026-10), GS P2 (7 units, seen about 12), VD P20 (7 units, seen about 18). Implementing during explore is AC negative item 4.
- Plan row: AC P4 and P5 (22 units, 2025-10 to 2026-05, one unit counts 44 spec requests). Trivial changes need no spec.
- Implement row: AC P2 (10 units, 7 c1), GS D1 steps 3 and 4. "Don't commit, I'll check it" recurs 2025-12 to 2026-10.
- PR row: GS P9 and P22 (draft PRs, batched pushes where CI is billed, 2026-09 to 2026-11), AC P24 (push and redeploy the preview when asked to fix on a preview, 6 units). Evolution: in 2026-02 the owner opened PRs personally (c7); agent-opened drafts are current.
- Babysit row: GS P13 and P14 (16 units, 2026-01 to 2026-11). Evolution: "push until green" (2026-08) became one push per phase where CI is billed (2026-09).
- Ship row: GS P12, P16, D5, D6 (32 units, 2026-03 to 2026-11, seen about 30). Red checks: strict green on the head commit since 2026-10; an exception needs the owner's word for that named check.
- Unattended row: AC P15 and D1 step 5 (6 units, 5 c1, 2026-05 to 2026-11), LL P20 (bounded briefs, no merge to default).
- "Don't ask me anything" grants no merge: reconciles AC D1 step 4 (standing authority) with GS D1 step 9 (merge always needs its own go in the task). A design choice; confirm if the owner ever grants standing merge authority.
- Push verified fixes on an owned PR branch: GS negative item 17 (1 unit, 2026-09) and AC P24 (preview push held back cost three round trips). The inverse of the most common git mistake.
- No mode words, plan git steps: GS D1 step 8. Plans name a commit and push cadence per phase (AC P4, P15), so an approved plan's git steps count as authorization. A design choice.
- Do every step your tools allow: AC P3 (15 units, 12 c1, about 50 instances, 2025-07 to 2026-11, the most corrected mistake in that report), VD P2 (14 units), IN section 4. Evolution: "tell me what to run" (2026-03) gave way to "do it yourself" (from 2026-03, firm by 2026-05).

## Scope
- Change only what the request names: GS P3 (16 units, 14 c1, 2024-09 to 2026-11, "no regressions" stated in 33 to 52 prompts), FE P4 (10 units), AC P18.
- Add nothing unasked: GS P4 (8 units, seen about 7), AC P18 (7 units), CA negative item 5 (about 15 review comments), IN P9.
- No flags, shims, v2 copies; unreleased paths in place: GS P8 (7 units, 6 c1, 2026-02 to 2026-11), FE P15 (12 units), FE negative item 18. GS P8 excludes paths already used in production and public APIs, which is why core.md says unreleased and keeps contracts additive. Evolution: a 2026-02 v2 folder with fallback and its own flag is superseded; flags refused for ticket work from 2026-08.
- One branch and PR per repo: GS P9 (21 units, 2026-05 to 2026-11, seen about 15). Splits accepted in context (risk, rollback order, major dependency); the reason matters, not a count.

## Simplicity and code shape
- Search before writing: CA P1 (22 units, 2024-09 to 2026-10), GS P5 (8 units), FE P2 (14 units), AC P17 (10 units).
- Copy the closest sibling: CA P2 (8 units), FE P3 (13 units, seen 12+), VD P9.
- Is this necessary, no base class: CA P3 and P4 (28 units, 2024-10 to 2026-11), GS P6 (14 units). Evolution: 2024 to 2025 review asks for factories and base classes are superseded; the 2026 rule is no abstraction ahead of need. Open nuance, kept out of core.md for space: when the owner names future callers (2026-02, 2026-10), a generic name and parameter shape is fine, still with no inheritance (CA D2 step 3).
- Platform and official SDKs: CA P19 (15 units, 2024-12 to 2026-11), FE P2. Evolution: hand-rolled integrations (2025-01) superseded by official clients (2026-04, 2026-08). A small custom runner for cost reasons stays possible after exploration (2026-10).
- Delete restating comments: CA P8 (7 units, at least 36 requests in one prompt history, 2026-04 to 2026-11). Stricter over time.
- Refactor changes structure only: CA P9 to P11 (18 units, 2024-09 to 2026-07).
- Cleanup pass and delete unused: CA P12 and P13 (23 units; in one audit 4 of 9 "dead" routes were live), GS P7 (11 units, net-negative line goals from 2026-08), DA P9.
- Env var only for secrets: IN P10 (10 units, 8 c1, 2024-10 to 2026-11). Evolution: the 2024 habit of making tunables env vars is superseded.

## Verification and done
- Never say fixed before the real flow: VD P1 (about 15 units, over 100 mentions of false done claims across slices, 2025-05 to 2026-11), FE P20 (9 units), IN P20, AC D4. The largest theme in VD.
- Prove the environment runs your code: VD P3 and P4 (20 units, 2024-10 to 2026-11), IN P1 (17 units, about 50 asks about stale or unwired previews, the most repeated request in IN).
- Two failed fixes: VD P5 (about 10 units, 2024-12 to 2026-02), AC P16 (7 units, about 25 instances), FE D3.
- Disprove before naming a cause: VD P7, P8, P9 (26 units, 2025-01 to 2026-11).
- General cause, containment is not a fix: VD P11 and P12 (16 units, 2026-01 to 2026-11).
- Check every layer before "does not exist": VD P24 (about 9 units), AC P17 (false "can't" claims, about 8), FE D9 step 4 (read the default branch, not a PR branch).
- Build, lint, typecheck, tests: VD P18 (5 units, seen about 20, added to nearly every plan from 2026-03).
- Shipped means verified in prod with rechecks: VD P14 (about 16 units, 2026-05 to 2026-11), GS P16, IN P20. Rechecks at about 2 h and 24 h are from VD D4.

## Reporting
- TL;DR first: AC P6 (23 units, over 200 TL;DR requests, rising every month, 2025-10 to 2026-11).
- Two options and a pick, batched a/b/c: AC P8 (10 units, about 50 instances). Two for one decision, numbered a/b/c for a batch; both forms date from 2026-08.
- Confidence before merge: GS P15 (11 units, seen about 20), VD P16 (about 9 units), AC P9 (8 units). The owner has used a bar of about 90 percent.
- Report while waiting, schedule promised checks: AC P10 (8 units, about 80 nudges, 2026-08 to 2026-11; one loop went silent for 8 hours), VD negative item 12.
- End-of-round list and cleanup: AC P22 (14 units, about 90 instances, 2026-07 to 2026-11), IN P21 (7 units), GS P16.
- Persist corrections to an instruction file, no auto-memory: AC P19 (15 units, 2026-02 to 2026-09). Conflict: one rule said "persist to memory" (2026-08) and auto-memory was switched off (2026-08); explicit instruction files are the reconciled reading.

## UI
- Calm by default: FE P1 (28 units, 12 c1 and 14 c2, 2025-01 to 2026-11, single units seen 15 to 20 times). The owner's taste, held across every project.
- Project components and icons, match siblings: FE P2 and P3 (27 units, 2024-12 to 2026-11).
- URL state and no loading flash: FE P5 (16 units, 2024-10 to 2026-11) and FE P6 (15 units). Open: a short delay before skeletons (one c5 unit, 2026-09).
- Write shows everywhere: FE P7 (12 units, 2025-07 to 2026-11). Evolution: confirm-first toggles (2024-10) superseded by optimistic updates (from 2025-10).
- Server-side filtering, no silent caps: FE P9 and P10 (18 units, 2024-09 to 2026-05).
- Widths and rejected attempts: FE P19 (5 units), FE P21 and D3 (11 units; the HTML-mockup form only from 2026-10).

## Data and production
- Dry run, limit, one then sample then all: DA P10, P11, P13 (22 units, 2024-10 to 2026-11), VD P19 (4 units), IN P16.
- Before a drop: DA P9 (8 units, seen about 7). The yes itself is a hard constraint above.
- Partial updates, existing records, additive contracts: DA P7 (8 units, 2025-01 to 2025-12) and DA P15 (6 units, 2026-02 to 2026-11).
- Confirm the target database, isolated branch: DA P17 (8 units, 6 c1, 2025-12 to 2026-11; a migration once ran against the wrong database), IN P22.
- Server-side authorization, keep the guard: IN P5 and P6 (17 units, mostly c1, 2025-03 to 2026-11). Conflict: in one 2026-04 case a check was weakened under time pressure, but in 2026-10 the owner chose a scoped bypass flag over deleting a guard; the trend wins.
- Serverless memory, heavy work off the request path: IN P4 (7 units, 4 c1 corrections, 2025-01 to 2026-08) and IN P15 (15 units). Applies only where code runs as serverless functions.
- Paid or bulk runs: IN P16 (8 units, 2025-10 to 2026-11), LL P14 (stages of 1, 10, hundreds; 4 units). The 50 to 100 step is from IN.
- Live-data pages, say if a step writes: VD section 4 (added 2026-11), IN P23. A click by text once sent a real write.

## LLM features
- Model does judgment only: LL P1 (6 units, 2026-09 to 2026-11).
- Invariants in code: LL P2 (6 units, 2026-04 to 2026-11).
- No heuristics around a model decision: LL P3 (5 units, one c2 unit with 5 incidents, 2025-01 to 2026-10). Not a reversal of the previous line: judgment goes to the prompt, invariants to code, guards only after an observed failure.
- Old and new runs on the same inputs: LL P4 and P6 (14 units, 2026-03 to 2026-11, strongest repeated behavior in LL). A rewrite that returned 0 results was rejected.
- Read traces, no internals to users: LL P5 (9 units, 6 c1) and LL P16 (4 c1 units, 2026-02 to 2026-10). Evolution: "users may see more" (2026-07) superseded by a presentation-layer mapping.

## Defaults and heuristics
- Smallest diff for hotfixes, best simple design for rebuilds: CA section 4 (2025-06, 2026-05, 2026-08). Context-dependent, so a default.
- Parallel I/O, cheapest first for paid calls: IN P17 (9 units, 2024-10 to 2026-10; 2 units in 2026-11 for the paid exception).
- Soft deletes, stable ids, database constraints: DA P8 (3 c1 units over two years), DA P4 (7 units), DA P5 (6 units, seen about 8).
- Evidence gates, cheap deterministic methods first: GS P20 (5 mixed-class units, 2026-08 to 2026-11, so a default only), DA P25 (5 units), LL P12.

## Open questions
- Tests: VD section 4 table (2025-02 to 2026-11). Recent explicit guidance (2026-10 onward, c1, plus a large test pruning under a boundary-test policy in 2026-11) says test boundaries and delete implementation-pinning tests. A third-party rule file the owner edited in 2026-10 still says tests first and 80 percent minimum. A 2026-09 unit says respect the coverage gate while pruning. No unit states the current gate. Ask the owner whether the 80 percent line stays, becomes a CI-only gate, or goes.
- Scripts on production targets: DA section 4. The owner ran migrations and scripts by hand 2025-12 to 2026-07; from 2026-09 the agent runs them on isolated branches or after a go. One superseding unit sits outside the data cluster and was not checked.
- Review gates: LL section 4 (2026-10, 2026-11, 2026-11). The owner pushed against too many pending items, too few notes and too few flags. Only the method is stable.

## Skills
- The skill list is fixed by the repo plan, not mined. Each "use when" line paraphrases the scope the plan gives that skill.

## Considered and left out of core.md
- TypeScript feature folders, class services with one exported instance, no barrel files: CA P14 to P16 (28 units). Strong but stack-specific; belongs in a repo's own instructions or a refactor reference.
- Down migrations: DA P16 (about 21 asks, all 2024-09 to 2025-10, none in 2026). Old evidence; 2026 units point at forward-only safety. Left to `schema-and-query-review`.
- Table shape (one table per provider or shared columns plus JSON): DA section 4, unresolved. Left to `schema-and-query-review`.
- Cost claims tied to the billed meter: IN P3 (11 units, 2026-09 to 2026-11). Left to `cost-reduction-pass`.
- Writing style (no em dashes, plain words): AC P20 (6 units, mandatory since 2026-08). Cut for space; this repo's validator enforces the dash rule, and a writing skill is the better home.
- Check git history before reversing a teammate's recent choice: GS P24 (3 units, 2026-11). Too narrow for every session.
- Size and indexes before querying production: DA P18 (4 units). Left to `schema-and-query-review`.
