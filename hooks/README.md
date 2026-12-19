# Hooks

One script, `shared/agent_guard.py`, serves both harnesses. It is Python 3 standard library only. It reads the hook JSON on stdin, makes no network calls, writes no files, and never edits code. Hooks are opt-in: the installer does not turn them on.

## What it checks

Pre-action (`agent_guard.py pre`, event `PreToolUse` on shell commands). A match blocks the command with exit code 2 and a reason on stderr.

| Rule | Blocks | Default |
|---|---|---|
| `force-push` | `git push --force`, `-f`, `--force-with-lease`, `+refspec` | on |
| `no-verify` | `git commit/push/merge --no-verify`, `git commit -n` | on |
| `author-override` | `git -c user.email=...`, `--author` on commit, merge, rebase, cherry-pick, am, revert | on |
| `prod-deploy` | `vercel --prod`, `vercel promote`, `netlify --prod`, `fly deploy`, `firebase deploy`, `wrangler deploy`, `terraform apply/destroy`, `kubectl apply/delete` | on |
| `rm-root` | `rm -r` on `/`, `~`, `$HOME`, `.git` | on |
| `drop-data` | `DROP TABLE/DATABASE/...`, `TRUNCATE TABLE`, `DELETE FROM x` with no `WHERE`, `deleteMany({})`, `dropDatabase(` | on |
| `push-default-branch` | `git push origin main` or `master` | off |
| `hard-reset` | `git reset --hard`, `git clean -f`, `git checkout -- .`, `git restore .` | off |
| `branch-delete-remote` | `git push --delete` | off |
| `merge-publish` | `gh pr merge`, `npm/pnpm/yarn/bun/cargo publish`, `twine upload` | off |
| `pr-not-draft` | `gh pr create` without `--draft` or `-d` | on |

The four rules that are off block routine work in many repos (solo repos push to `main`; close-out deletes merged branches; repo sync resets). Turn them on per machine or per project with `AGENT_GUARD_ENABLE="push-default-branch,hard-reset"`.

Post-action (`agent_guard.py post`, event `PostToolUse` on file edits). The edit has already happened. Exit code 2 sends the message to the agent so it fixes or reports the problem. `code-comment` is the exception. On its own it adds a note and does not block.

| Rule | Fires when the edit | Why |
|---|---|---|
| `secrets` | writes a private key, cloud or API key, token, JWT, or a connection string with a password | Secrets pasted into chat end up in files and commits |
| `test-skip` | adds `.skip`, `.only`, `xit`, `@pytest.mark.skip` and similar to a test file | A skipped test is a silent way to make a red suite green |
| `new-dependency` | adds or changes a dependency line in a package manifest | New dependencies need a reason |
| `prose-dash` | puts an em dash or en dash in a `.md`, `.mdx` or `.txt` file | House writing style |
| `code-comment` (off by default, advisory) | adds a comment line to a code file. Lines with `ponytail:`, lint or type directives, and shebangs pass. A `Write` of a whole file counts every comment in it | Comments that restate code rot. Alone, it exits 0 and gives the agent a note with the path and the number of comment lines, no excerpt. Turn on with `AGENT_GUARD_ENABLE="code-comment"` |

## Override and configuration

- One call, after the user approves it in the conversation: prefix the command with `ALLOW_<RULE>=1` as an env assignment in front of the command (the same text elsewhere in the line does not count), for example `ALLOW_PROD_DEPLOY=1 vercel --prod`. `FORCE_PUSH=1` and `FORCE_PROD=1` also work, so an older guard that uses those names can run beside this one.
- Turn a rule off: `AGENT_GUARD_DISABLE="new-dependency,test-skip"` in the environment the harness runs in.
- The `start-work` skill's empty first push is the one standing use of an override: `ALLOW_NO_VERIFY=1 git -C "$wt" push --no-verify -u origin <branch>`, only when a hook blocks that push.
- There is no config file. Environment variables are the whole configuration.

## Install

Print the config with the right absolute path:

```
scripts/install --print-hooks
```

Claude Code: merge the printed `hooks` object into `~/.claude/settings.json` (all projects) or `.claude/settings.json` (one project). Hook entries from different settings files merge, so this does not replace hooks you already have.

Codex: put the same object in `$CODEX_HOME/hooks.json` (usually `~/.codex/hooks.json`) or a project's `.codex/hooks.json`. Codex asks you to review and trust a new hook before it runs.

Remove: delete the two entries you pasted. Nothing else was installed.

## Contract

- Events: `PreToolUse` with matcher `Bash|exec_command`; `PostToolUse` with matcher `Write|Edit|MultiEdit|apply_patch`.
- Input: stdin JSON with `tool_name` and `tool_input`. Pre reads `tool_input.command` or `tool_input.cmd` (string or argv list). Post reads `tool_input.file_path` or `path`, and the new text from `content`, `new_string`, `edits[].new_string`, or a patch in `input`, `patch` or `command` (Codex sends the `apply_patch` text in `command`). Only added lines of a patch count, and each file of a patch is checked under its own path.
- Output: exit 0 and silence when nothing matches. Exit 2 with one line per rule on stderr when something matches. When `code-comment` is the only match, exit 0 and print one JSON object on stdout: `{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "..."}}`. Claude Code and Codex both add `additionalContext` to the model's context without an error. When `code-comment` matches beside another rule, it is one more stderr line in the exit 2 output.
- Failure handling: invalid JSON, missing fields, an unknown mode, or any internal error exits 0. The guard fails open. A broken guard must not stop work.
- Runtime: about 20 ms per call, measured on one laptop (Python start). Commands are scanned up to 8,000 characters and edits up to 400,000. Set the hook timeout to 10 seconds.
- It does not call a model. Every check is a regular expression.

## Known limits and false positives

- The pre-action rules match text, not a parsed shell. A command built from variables, or run through `sh -c` with odd quoting, can pass. It is a guard against mistakes, not against an agent that tries to evade it.
- Text inside heredocs and `-m`, `--body`, `--title` strings is ignored, so a commit message that mentions a force push passes. SQL is the exception: `drop-data` scans quoted text, so a commit message that contains `DROP TABLE users` is blocked. A command that starts with `grep`, `rg`, `git log`, `git grep`, `git show` or `git diff` is treated as a search and passes.
- `new-dependency` fires on a version bump and on a `"version": "1.2.0"` line. It is advisory.
- `secrets` skips `.env.example`, `.env.sample` and `.env.template`, and values that look like placeholders. It misses plain passwords and cookies.
- `prod-deploy` knows a fixed list of CLIs. A deploy through a custom script passes.

## What was tested

- `python3 hooks/tests/test_agent_guard.py`: triggers, non-triggers, overrides, opt-in rules, invalid input, a Codex-style argv command, a Codex-style patch, and a time limit on a 220 KB command.
- Live in Claude Code (2026-11-27), on an earlier version of the script: `PostToolUse` on `Write` showed the `test-skip` message to the agent, and `PreToolUse` let a command through with the legacy flag while an older guard was also installed. The override matching and four rules changed after that run and have unit tests only. So does the advisory `code-comment` note.
- Live in Claude Code 2.1.346 (2026-12-19): a `Write` that added one comment line gave the agent the `code-comment` note through `additionalContext`, with no error.
- Live in Codex CLI 0.179.0 (2026-12-19): `apply_patch` sends the patch text in `tool_input.command`, and the shell tool is named `Bash`. A patch with an em dash in a `.md` file exited 2 and the agent quoted the `prose-dash` message. With the hook installed in `~/.codex/hooks.json` and trusted, the agent quoted the `code-comment` note with no block, and a force push was blocked before it ran. Codex runs a new hook only after you trust it in `/hooks`.

## Checks that were considered and left out

Left out because they need judgment, are noisy, or already exist elsewhere: a merge gate that checks CI and review state (needs network and a project's own definition of green), comment detection (a pre-push git hook does this better than a per-edit hook), a "scope exceeded" check (needs the request, which is judgment), debug-log leftovers and barrel-file detection (project lint rules do this), and a stop-time check for pending waits.
