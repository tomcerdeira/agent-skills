# Instructions for agents working in this repository

This repo holds the owner's personal agent skills. Treat every file as a product other agents read.

- Run `scripts/validate` before you say a change is done. It must print `OK`.
- A skill lives in `skills/<name>/SKILL.md`. The folder name equals the `name` field. Use only portable frontmatter keys: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
- A description says what the skill does, when to use it with real trigger phrases, and when not to. Keep it under 1,024 characters.
- Keep `SKILL.md` under 150 lines when you can (the validator fails at 500). Move long tables and checklists to `references/`, one level deep.
- Keep `principles/core.md` under 130 lines and 9,000 characters. To add a line, cut a weaker one.
- Change guidance through the `skill-maintenance` procedure: evidence first, proposal, owner approval, then the edit. An edit the owner dictates word for word needs no proposal.
- Never add names of the owner's companies, customers or people. Vendor tool names are fine. Never add quotes with private detail. Never add raw session text.
- Never copy text from another skills repo or rule pack. Write the general lesson fresh.
- Write plain English: short sentences, active voice, no em dashes, sentence-case headings.
- Hooks stay standard-library Python, with no network and no file writes, and fail open. Each new rule needs a trigger test and a non-trigger test in `hooks/tests/`.
- Do not commit or push unless the owner asks.
