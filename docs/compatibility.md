# Compatibility

Facts below come from the official documentation of each harness, read on 2026-11-27. Harnesses change. Check again when something stops working.

## Skills

| | Claude Code | Codex |
|---|---|---|
| Personal skills folder | `~/.claude/skills/<name>/` | `~/.agents/skills/<name>/` |
| Project skills folder | `.claude/skills/` | `.agents/skills/` |
| Follows links to folders | Yes | Yes |
| Format | `SKILL.md` with `name` and `description` | Same |

The skills use only the portable frontmatter keys, so one folder serves both. No harness-specific copy exists.

## Always-on instructions

| | Claude Code | Codex |
|---|---|---|
| Global file | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` |
| Import syntax | `@path` | None |
| Size limit | Not stated | 32 KiB for the whole chain |

`scripts/install --principles` adds an `@` import for Claude Code, so the file stays in this repo. For Codex it copies the text of `principles/core.md` into a marked block, because Codex has no import. Run the installer again after you change the principles.

## Hooks

| | Claude Code | Codex |
|---|---|---|
| Config file | `~/.claude/settings.json` | `~/.codex/hooks.json` or `[hooks]` in `config.toml` |
| Events used | `PreToolUse`, `PostToolUse` | Same names |
| Shell tool name | `Bash` | `exec_command` |
| Edit tool names | `Write`, `Edit`, `MultiEdit` | `apply_patch` |
| Block | Exit code 2, reason on stderr | Same |
| Trust step | None | The user must trust a new hook |
| Tested here | Unit tests and one live run | Unit tests only |

The guard never uses the "ask" decision, because Codex does not support it on `PreToolUse`.

## Other harnesses

Any harness that reads Agent Skills folders can load `skills/`. Point it at the folder or link the folders the way `scripts/install` does. The hook reads a JSON object with `tool_name` and `tool_input` on stdin, so a harness with that contract can run it. Nothing else was tested.

## Not included on purpose

- No MCP server configuration. The owner's setup is per machine and holds credentials.
- No model or effort settings. They belong to the harness config.
- No plugin package. Links are enough for one person.
