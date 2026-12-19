#!/usr/bin/env python3
"""Run: python3 hooks/tests/test_agent_guard.py"""
import json
import os
import subprocess
import sys
import time
import unittest

GUARD = os.path.join(os.path.dirname(__file__), "..", "shared", "agent_guard.py")
FAKE_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"  # built at runtime so no scanner flags this file
FAKE_URL = "postgres://app:" + "s3cretpassw0rd" + "@db.internal:5432/app"


def run(mode, payload, env=None, raw=None, stdout=False):
    data = raw if raw is not None else json.dumps(payload)
    p = subprocess.run([sys.executable, GUARD, mode], input=data, capture_output=True, text=True,
                       env={**os.environ, **(env or {})}, timeout=10)
    return (p.returncode, p.stderr, p.stdout) if stdout else (p.returncode, p.stderr)


def bash(command):
    return {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}}


def edit(path, text, tool="Edit"):
    key = "content" if tool == "Write" else "new_string"
    return {"hook_event_name": "PostToolUse", "tool_name": tool, "tool_input": {"file_path": path, key: text}}


class Pre(unittest.TestCase):
    BLOCK = {
        "git push --force origin feat/x": "force-push",
        "git push -f": "force-push",
        "git push origin +feat/x": "force-push",
        "git -C /repo push --force-with-lease": "force-push",
        "git commit --no-verify -m wip": "no-verify",
        "git -c user.email=a@b.c commit -m x": "author-override",
        "git commit --author='A <a@b.c>' -m x": "author-override",
        "vercel deploy --prod": "prod-deploy",
        "cd app && vercel --prod --yes": "prod-deploy",
        "vercel promote dpl_123": "prod-deploy",
        "vercel ls app --prod && vercel deploy --prod": "prod-deploy",
        "vercel --scope team ls --prod": "prod-deploy",
        "terraform apply -auto-approve": "prod-deploy",
        "rm -rf ~": "rm-root",
        "rm -rf /": "rm-root",
        "rm -rf .git": "rm-root",
        'psql "$URL" -c "DROP TABLE users"': "drop-data",
        "mongosh --eval 'db.users.deleteMany({})'": "drop-data",
        'psql -c "delete from sessions"': "drop-data",
        'psql -c "DELETE FROM app.sessions;"': "drop-data",
        "rm -rf ~/": "rm-root",
        'rm -rf "$HOME"': "rm-root",
        "rm --recursive --force /": "rm-root",
        "git commit -n -m wip": "no-verify",
        "echo ALLOW_FORCE_PUSH=1 && git push --force": "force-push",
        "gh pr create --title x --body y": "pr-not-draft",
        "gh pr create --title 'add --draft later' --fill": "pr-not-draft",
        "gh pr create --fill && echo --draft": "pr-not-draft",
    }
    ALLOW = [
        "git push -u origin feat/x",
        "git push",
        "git status && git log --oneline -5",
        "git commit -m 'never use git push --force or vercel --prod'",
        "gh pr create --draft --title 'fix' --body 'do not run rm -rf / here'",
        "vercel deploy",
        "vercel env ls preview",
        "vercel ls app --scope team --prod",
        "vercel inspect $(vercel list app --prod | head -1)",
        "vercel metrics some.metric -a p75 --prod",
        "vercel alias set dpl-abc.example.app my-branch.preview.example.com",
        "git push origin main",
        "git reset --hard origin/main",
        "git push origin --delete feat/x",
        "terraform plan",
        "rm -rf node_modules dist",
        "rm -rf ./build",
        "git checkout -b feat/main-menu",
        "git push origin feat/main-nav",
        "psql -c \"delete from sessions where expires_at < now()\"",
        "cat <<'EOF' > notes.md\nnever run git push --force\nEOF",
        "echo vercel | cat; ls --prod",
        "git log --author=me --oneline",
        "git shortlog --author=x",
        'grep -rin "drop table" migrations',
        "git log -S'DROP TABLE' -- db",
        "gh pr merge 12 --squash",
        "npm publish",
        "cd app && ALLOW_PROD_DEPLOY=1 vercel --prod",
        "gh pr create -R o/r --draft --fill",
        "gh pr create -d --title x",
        "gh pr view 12 && gh pr ready 12",
    ]

    def test_blocks(self):
        for command, rule in self.BLOCK.items():
            code, err = run("pre", bash(command))
            self.assertEqual(code, 2, command)
            self.assertIn(f"[{rule}]", err, command)

    def test_allows(self):
        for command in self.ALLOW:
            code, err = run("pre", bash(command))
            self.assertEqual(code, 0, f"{command!r} -> {err}")

    def test_override_and_disable(self):
        self.assertEqual(run("pre", bash("ALLOW_FORCE_PUSH=1 git push --force"))[0], 0)
        self.assertEqual(run("pre", bash("ALLOW_PROD_DEPLOY=1 git push --force"))[0], 2)
        self.assertEqual(run("pre", bash("git push --force"), env={"AGENT_GUARD_DISABLE": "force-push"})[0], 0)

    def test_opt_in_rules(self):
        env = {"AGENT_GUARD_ENABLE": "push-default-branch,hard-reset,branch-delete-remote,merge-publish"}
        for command, rule in {"git push origin main": "push-default-branch", "git push origin HEAD:master": "push-default-branch",
                              "git reset --hard origin/main": "hard-reset", "git clean -fd": "hard-reset",
                              "git push origin --delete feat/x": "branch-delete-remote",
                              "gh pr merge 12 --squash": "merge-publish", "npm publish": "merge-publish"}.items():
            code, err = run("pre", bash(command), env=env)
            self.assertEqual(code, 2, command)
            self.assertIn(f"[{rule}]", err)

    def test_legacy_flags(self):
        self.assertEqual(run("pre", bash("FORCE_PUSH=1 git push --force"))[0], 0)
        self.assertEqual(run("pre", bash("FORCE_PROD=1 vercel --prod"))[0], 0)

    def test_codex_argv_command(self):
        self.assertEqual(run("pre", {"tool_name": "exec_command", "tool_input": {"command": ["git", "push", "-f"]}})[0], 2)
        self.assertEqual(run("pre", {"tool_name": "exec_command", "tool_input": {"cmd": "git push -f"}})[0], 2)

    def test_fails_open_on_bad_input(self):
        for raw in ("", "not json", "[]", "null", '{"tool_input": null}', '{"tool_input": {"command": 5}}'):
            self.assertEqual(run("pre", None, raw=raw)[0], 0, raw)
            self.assertEqual(run("post", None, raw=raw)[0], 0, raw)
        self.assertEqual(run("unknown-mode", bash("git push -f"))[0], 0)

    def test_fast(self):
        start = time.time()
        run("pre", bash("git status " * 20000))
        self.assertLess(time.time() - start, 3)


class Post(unittest.TestCase):
    def test_secrets(self):
        for text in (f"aws_key = '{FAKE_KEY}'", f"DATABASE_URL={FAKE_URL}",
                     "-----BEGIN OPENSSH " + "PRIVATE KEY-----\nabc"):
            code, err = run("post", edit("src/config.ts", text))
            self.assertEqual(code, 2, text[:20])
            self.assertIn("[secrets]", err)

    def test_secret_non_triggers(self):
        for path, text in (("src/config.ts", "const url = process.env.DATABASE_URL"),
                           ("README.md", "postgres://user:password@localhost:5432/db"),
                           ("docs/setup.md", "export KEY=<your-api-key>"),
                           (".env.example", f"DATABASE_URL={FAKE_URL}"),
                           ("src/a.ts", "postgres://${USER}:${PASSWORD}@host/db")):
            code, err = run("post", edit(path, text))
            self.assertEqual(code, 0, f"{path}: {err}")

    def test_test_skip(self):
        code, err = run("post", edit("src/user.test.ts", "it.skip('saves', () => {})"))
        self.assertEqual(code, 2)
        self.assertIn("[test-skip]", err)
        self.assertEqual(run("post", edit("tests/test_user.py", "@pytest.mark.skip\ndef test_a(): ..."))[0], 2)
        self.assertEqual(run("post", edit("src/user.test.ts", "it('saves', () => {})"))[0], 0)
        self.assertEqual(run("post", edit("src/skip.ts", "list.skip(1); it.skip"))[0], 0)

    def test_dependency_note(self):
        code, err = run("post", edit("package.json", '"left-pad": "1.0.0"'))
        self.assertEqual(code, 2)
        self.assertIn("[new-dependency]", err)
        self.assertEqual(run("post", edit("package.json", "{}", tool="Write"))[0], 0)
        self.assertEqual(run("post", edit("package.json", '"test": "vitest run"'))[0], 0)
        self.assertEqual(run("post", edit("package.json", '"version": "1.2.0"'))[0], 2)  # known false positive, advisory only
        self.assertEqual(run("post", edit("requirements.txt", "requests==2.32.0"))[0], 2)
        self.assertEqual(run("post", edit("src/package.ts", "x"))[0], 0)

    def test_codex_apply_patch(self):
        patch = f"*** Begin Patch\n*** Update File: src/db.py\n-old\n+URL = '{FAKE_URL}'\n*** End Patch"
        code, err = run("post", {"tool_name": "apply_patch", "tool_input": {"input": patch}})
        self.assertEqual(code, 2)
        self.assertIn("src/db.py", err)
        removed = f"*** Begin Patch\n*** Update File: src/db.py\n-URL = '{FAKE_URL}'\n+URL = os.environ['URL']\n*** End Patch"
        self.assertEqual(run("post", {"tool_name": "apply_patch", "tool_input": {"input": removed}})[0], 0)

    def test_codex_patch_in_command(self):
        def patch(body):
            return {"tool_name": "apply_patch", "tool_input": {"command": f"*** Begin Patch\n{body}\n*** End Patch"}}
        two = f"*** Add File: notes.md\n+plain text\n*** Update File: src/db.py\n-old\n+URL = '{FAKE_URL}'"
        code, err = run("post", patch(two))
        self.assertEqual(code, 2)
        self.assertIn("secrets", err)
        self.assertIn("src/db.py", err)
        self.assertEqual(run("post", patch("*** Add File: src/a.py\n+x = 1")), (0, ""))
        self.assertEqual(run("post", {"tool_name": "Bash", "tool_input": {"command": f"echo '{FAKE_URL}'"}}), (0, ""))

    def test_prose_dash(self):
        code, err = run("post", edit("docs/plan.md", "fast \u2014 and safe"))
        self.assertEqual(code, 2)
        self.assertIn("[prose-dash]", err)
        self.assertEqual(run("post", edit("notes.txt", "pages 3\u20135"))[0], 2)
        self.assertEqual(run("post", edit("docs/plan.md", "fast, and safe - really"))[0], 0)
        self.assertEqual(run("post", edit("src/a.ts", "const s = '\u2014'"))[0], 0)

    def test_code_comment(self):
        on = {"AGENT_GUARD_ENABLE": "code-comment"}
        self.assertEqual(run("post", edit("src/a.ts", "// adds one\nx += 1"), stdout=True), (0, "", ""))  # off by default
        code, err, out = run("post", edit("src/a.ts", "// adds one\n// and two\nx += 1"), env=on, stdout=True)
        self.assertEqual((code, err), (0, ""))
        note = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(note["hookEventName"], "PostToolUse")
        self.assertIn("[code-comment]: src/a.ts: the edit added 2 comment line(s)", note["additionalContext"])
        self.assertNotIn("adds one", note["additionalContext"])
        self.assertEqual(run("post", edit("src/a.ts", "x += 1"), env=on, stdout=True), (0, "", ""))
        self.assertIn("[code-comment]", run("post", edit("a.py", "x = 1\n    # set x"), env=on, stdout=True)[2])
        code, err, out = run("post", edit("src/user.test.ts", "// focus\nit.only('x')"), env=on, stdout=True)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("[test-skip]", err)
        self.assertIn("[code-comment]", err)
        for path, text in (("src/a.ts", "// ponytail: global lock\nx()"), ("src/a.ts", "// eslint-disable-next-line\nx()"),
                           ("a.py", "#!/usr/bin/env python3\nx = 1  # noqa"), ("a.py", "url = 'http://x/#top'"),
                           ("README.md", "# Title"), ("src/a.ts", "const u = 'https://x.y'")):
            self.assertEqual(run("post", edit(path, text), env=on, stdout=True), (0, "", ""), text)
        kept = {"tool_name": "Edit", "tool_input": {"file_path": "a.ts", "old_string": "// keep\nx()",
                                                    "new_string": "// keep\ny()"}}
        self.assertEqual(run("post", kept, env=on, stdout=True), (0, "", ""))

    def test_disable(self):
        self.assertEqual(run("post", edit("a.test.ts", "it.only('x')"), env={"AGENT_GUARD_DISABLE": "test-skip"})[0], 0)


if __name__ == "__main__":
    unittest.main()
