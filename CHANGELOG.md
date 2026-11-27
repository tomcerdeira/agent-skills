# Changelog

## 2026-11-27

- First version. Twelve skills, the core principles, the guard hook with tests, three workflows, the installer and the validator.
- Added fifteen workflow skills from the owner's team catalog, with company details and the Claude-only `argument-hint` key removed. Two skills they mention (`pr-visuals`, `inspect-agent-run`) are not included.
- Guard: new rules `pr-not-draft` (on), `prose-dash` (on) and `code-comment` (off by default).
- New skill `house-code-style`: feature layout, thin routes, exported service instance, no barrels, naming, typed errors. The layout section of the refactor review file now points to it.
- Removed `prove-it-works`, `ship-readiness`, `delegation-briefs` and `spec-before-build`. They overlapped with `browser-verify`, `soak-check`, `ship-pr`, `babysit-pr`, `handoff`, `orchestrate` and `explore-report`. The plan template and plan review moved into `explore-report`. Not carried over: the pre-merge risk report format, the production cutover runbook, sub-agent brief and unattended-run rules, the close-out checklist. They stay in git history.
- Added a GitHub workflow that runs `scripts/validate` on each push.
- Evidence window: 2024-08 to 2026-11-27. See `docs/research-methodology.md`.
