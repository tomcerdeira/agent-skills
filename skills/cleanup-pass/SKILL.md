---
name: cleanup-pass
description: Code-hygiene pass. Aggressively strip code comments, because code must be self-explanatory and comments rot and mislead, plus dead code, DRY violations, over-engineering, unclear names and overloaded functions, stale docs, and AI tells in prose, with zero behavior change. Use when the user asks to clean the code, remove comments, delete dead code, de-bloat docs, unslop writing, or as the pre-merge cleanliness gate. Diff-scoped by default. "repo" for a standalone whole-repo round.
---

# Cleanup pass

Zero behavior change. The pass deletes noise. It never alters what the code does.

## Scope resolution

- **Default, diff-scoped, pre-merge.** Only what the current branch or PR ADDED. `git diff origin/<base>...HEAD`, added lines only. Never touch comments that exist on the parent branch. In the comment pass, never change executable code. Arguments may name another branch, PR, or worktree.
- **`repo`, standalone round.** Whole-repo. Run explore-first: produce a findings inventory using the `explore-report` skill. Its report contract and `/tmp/<topic>/` persistence apply. Each item carries file or function pointers and a confidence level. Get the user's go, then execute in tiers.

## 1. Comment pass. Aggressive by default

Doctrine: **code comments are a negative in this codebase.** Code should be self-explanatory, through naming, small functions, and clear structure. Comments rot. They go stale, stop representing what the code does, and then actively mislead both people and AI agents. The steady state we want is a repository with almost no comments at all.

**Deletion is the default for every comment in scope.** Do not look for reasons to delete. Look for the rare comment that can justify staying, and delete everything else. Removing almost all of them is the expected outcome of this pass, not overreach.

Delete on sight. The list is not exhaustive. The default covers everything:

- Provenance and process citations: audit item numbers, wave/PR/review references, "per the YYYY-MM-DD audit", ticket archaeology, decision codes, phase diaries
- Narration of what the next line does. Reviewer-facing justification of why a change is correct
- Restatements of the code. `// gate on pending_input` above `if (ctx.pending_input)`
- Explanations of what a function or block does. If it needs explaining, the fix is renaming or extracting, not annotating. Make that fix when it's small and safe. Delete the comment either way
- Doc-comment essays on exported symbols. At most one contract sentence survives, and only if the signature alone can't carry it
- Test narration: arrange/act/assert commentary, restated expectations
- Comments that contradict the code. Fix the code claim or delete. Never leave
- TODO/FIXME older than the current change. Either do it, file it in the tracker, or delete it. Parked intentions in code files are stale by definition

The only comments that may survive must each earn it, and get trimmed to their constraint core:

- A constraint the code cannot express AND whose violation breaks something non-obvious elsewhere: wire/back-compat contracts, cache/byte-stability and ordering requirements, provider-bug workarounds, safety/security boundaries
- Tooling-load-bearing markers and generated-file banners. Removing them breaks machinery
- `ponytail:` markers. They record a deliberate shortcut and its limit, repo instructions point at them, and the pre-push gate lets them pass. Keep each one to a single line

If you're unsure whether a comment qualifies as a keeper, it doesn't. Delete it. When a keeper survives, report it with its justification. An unjustified keeper in the report is a miss.

## 2. Dead code

- Prove death before deleting: knip/ts-prune/depcheck plus grep for zero references, including string-keyed lookups, ALL app trees in the repo, and cross-repo consumers when the symbol is exported. Re-run suspicious empty greps with `rg -a`. NUL bytes make files silently vanish from normal grep.
- Classify dead-vs-bug first. Code that looks dead may be a silent bug, for example a query clause that never matches because of a rename. That's a finding to report, not a deletion.
- When only a consumer dies, keep the generic machinery it used.
- Also delete: spent one-shot scripts, dead env vars, code reference AND provider config in the same pass, unused deps.

## 3. DRY, over-engineering, structure

- First question per unit: **"Does this need to exist at all?"**
- Extract duplicated logic. Split complex or oversized business logic into pieces.
- Flag over-engineering: unrequested abstractions, config for values that never change, speculative flexibility. Simplify when safe. Otherwise report as a finding.
- File organization: domain folders over filename prefixes, where the framework's conventions allow it. Some frameworks derive names from paths. Check before moving.

## 4. Names and function shape

Same scope as the rest of the pass: code the branch added, or the whole repo in repo mode. Each fix is a `refactor:` with zero behavior change. Before a rename, find every caller the way section 2 proves death.

- Rename when the name hides the intent. `elapsedDays`, not `d`. Verbs for functions, nouns for types. Drop suffixes like `Manager`, `Data`, or `Info` that add no meaning.
- Rename when the name is wrong. An `accountList` that holds a `Map` makes readers call list methods on it. Two names that differ only by a vague word, `ProductData` and `ProductInfo`, get one real difference or become one name.
- Split a function that does more than one thing, or that mixes business rules with low-level detail such as regex or byte handling. Extract the low-level part under a name that says what it does.
- In files the branch added, order code top-down: callers above callees, where the language allows it. Declare each variable next to its first use.
- Report, do not fix: exported functions with three or more positional arguments, hidden writes to shared state, `a.getB().getC()` chains into another module's internals, and functions that return or accept null so every caller must check. Fixing these changes a contract.

## 5. Doc hygiene, repo mode

- Stale docs go to an `archived/` folder. Incomplete-but-current docs get updated instead.
- One-time or point-in-time docs are DELETED, not archived. Git history is the archive.
- Active docs stay minimal and AI-agent-oriented: dense, path-anchored, file paths instead of prose explanations.
- README / AGENTS.md / CLAUDE.md: de-bloated but complete.

## 6. Unslop pass

Prose in scope gets the same treatment as comments. If it reads like a model wrote it, fix it or delete it. Do this after the comment pass, so you are not rewriting comments you are about to delete.

Run the `unslop` skill on that prose and apply every pattern. Scan, rewrite, add voice, then self-audit: "What makes this obviously AI generated?"

- Diff-scoped: added docs, keeper comments, and other prose this branch introduced.
- Repo mode: active docs and any keeper comments that survived section 1.
- Do not rewrite product UI strings unless the user asked for copy.
- Meaning stays. Tone matches the file. Zero behavior change still holds.

## Verification gate. Hard requirement

- Zero-delta baselines: typecheck clean→clean, lint problem-count unchanged, tests reduced only by exactly the ones deleted.
- Comment pass asserts a comment-only diff: no code, logic, or string literals touched.
- Unslop may change remaining prose and keeper comments. Still no executable code.
- Commit and push only on a PR branch this work owns. Otherwise leave the tree uncommitted.
- Push, then CI green. State a one-line confidence assessment, "no regressions because <reason>", before pushing.
- Report the net line count of the pass from `git diff --shortstat`. A cleanup that adds more lines than it removes needs one sentence that says why.

## Conventions

- Commits: `chore:` for deletions and sweeps, `refactor:` for extractions. One focused commit per item. Standalone rounds use `chore/*` branches.
- Risk ordering for standalone rounds. **Tier 0** bugs found in passing, fix first. **Tier 1** provably-dead pure deletions. **Tier 2** focused passes needing light verification. **Tier 3** structural work, report it, plan as its own project, don't do it inline. Gate, CI green, between tiers.
- Multi-repo rounds: orchestrate via the `orchestrate` skill. Subagents leave trees uncommitted. The orchestrator reviews diffs and commits.
