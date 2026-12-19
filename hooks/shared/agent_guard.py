#!/usr/bin/env python3
"""Deterministic guard for coding-agent tool calls. Stdlib only, no network, no file writes.

  agent_guard.py pre    PreToolUse on shell commands. Exit 2 blocks the call.
  agent_guard.py post   PostToolUse on file edits. Exit 2 tells the agent what to fix.
                        A code-comment finding alone is a note: JSON additionalContext on stdout, exit 0.

Input is the hook JSON on stdin (Claude Code and Codex use the same field names).
Any parse error exits 0: the guard fails open and never stops normal work.
Override one rule after the user approves it in the conversation: prefix the
command with ALLOW_<RULE>=1, for example `ALLOW_FORCE_PUSH=1 git push --force`.
Turn rules off for good with AGENT_GUARD_DISABLE="rule-a,rule-b".
Five rules are off by default because they block normal work in many repos:
push-default-branch, hard-reset, branch-delete-remote, merge-publish, code-comment.
Turn them on with AGENT_GUARD_ENABLE="push-default-branch,hard-reset".
"""
import json
import os
import re
import sys

SEP = r"[^|;&\n]*"  # ponytail: stays inside one simple command; a real shell parser if evasion matters

PRE_RULES = [
    ("force-push", rf"\bgit\b{SEP}\bpush\b{SEP}(\s--force(-with-lease)?\b|\s-f\b|\s\+[\w./-]+)",
     "Force push rewrites shared history."),
    ("push-default-branch", rf"\bgit\b{SEP}\bpush\b{SEP}\s(origin\s+)?(HEAD:)?(main|master)\b",
     "Direct push to the default branch. Open a pull request instead."),
    ("no-verify", rf"\bgit\b{SEP}\b((commit|push|merge)\b{SEP}\s--no-verify\b|commit\b{SEP}\s-[a-mo-z]*n\b)",
     "--no-verify skips the repo's own checks. Fix the failing check."),
    ("author-override", rf"\bgit\b{SEP}(-c\s+user\.(email|name)=|"
                        rf"\b(commit|merge|rebase|cherry-pick|am|revert)\b{SEP}\s--author[=\s])",
     "Do not override git author identity. Use the repo's configured identity."),
    ("prod-deploy", rf"\b(vercel\b(?!\s+(ls|list|inspect|logs|metrics)\b){SEP}(\s--prod\b|\spromote\b)|netlify\b{SEP}\s--prod\b|"
                    rf"fly\s+deploy\b|firebase\s+deploy\b|wrangler\s+(deploy|publish)\b|"
                    rf"terraform\b{SEP}\s(apply|destroy)\b|kubectl\b{SEP}\s(delete|apply)\b)",
     "This changes a live environment."),
    ("hard-reset", rf"\bgit\b{SEP}\s(reset\s+--hard|clean\s+-[a-z]*f|checkout\s+--\s+\.|restore\s+\.)",
     "This discards uncommitted work. Check `git status` and confirm nothing is needed."),
    ("rm-root", r"\brm\s+(-\S+\s+)*?(-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)\s+(-\S+\s+)*"
                r"[\"']?(/|~/?|\$HOME/?|\$\{HOME\}/?|/\*|~/\*|\.git/?)[\"']?(\s|$)",
     "Recursive delete of a root, home, or .git path."),
    ("drop-data", r"\b(drop\s+(database|schema|table|collection|index)\b|truncate\s+table\b|"
                  r"dropDatabase\(|\.deleteMany\(\s*\{\s*\}\s*\)|delete\s+from\s+[\w.]+\s*(;|\"|'|$))",
     "This destroys data. Prove nothing reads it and that a backup exists first."),
    ("branch-delete-remote", rf"\bgit\b{SEP}\bpush\b{SEP}\s(--delete|-d)\s", "This deletes a remote branch."),
    ("merge-publish", r"\bgh\s+pr\s+merge\b|\b(npm|pnpm|yarn|bun|cargo)\s+publish\b|\btwine\s+upload\b",
     "This merges a pull request or publishes a package. Both need the owner's go."),
    ("pr-not-draft", rf"\bgh\s+pr\s+create\b(?!{SEP}\s(--draft|-d)\b)",
     "Open pull requests as drafts: add --draft. A ready PR can start paid CI."),
]
MAX_SCAN = 8000  # ponytail: regex cost grows with length; longer commands are scanned only up to here
RAW_RULES = {"drop-data"}  # SQL usually sits inside quotes, so scan the raw command
READ_ONLY = re.compile(r"\s*(grep|rg|ag|git\s+(log|grep|show|diff))\b")  # a search for the words is not the act
OPT_IN = {"push-default-branch", "hard-reset", "branch-delete-remote", "merge-publish", "code-comment"}
LEGACY_FLAGS = {"force-push": "FORCE_PUSH", "prod-deploy": "FORCE_PROD"}  # so an older guard can run beside this one

SECRET_RULES = [
    ("private key", r"-----BEGIN (RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
    ("AWS access key", r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("GitHub token", r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{60,}\b"),
    ("Slack token or webhook",
     r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b|hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]+"),
    ("API key", r"\bsk-(ant-|proj-|live-)?[A-Za-z0-9_-]{24,}\b|\bAIza[0-9A-Za-z_-]{35}\b"),
    ("connection string with password",
     r"\b(mongodb(\+srv)?|postgres(ql)?|mysql|redis|amqps?)://[^\s:/@'\"]+:[^\s@'\"${}<>]{6,}@"),
    ("JWT", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
]
PLACEHOLDER = re.compile(r"(example|placeholder|changeme|your[-_]?|dummy|xxxx|<[^>]+>|\*{4,}|:pass(word)?@)", re.I)
TEST_FILE = re.compile(r"(^|/)(tests?|__tests__|spec)/|\.(test|spec)\.[jt]sx?$|(^|/)test_[^/]+\.py$|_test\.(py|go)$")
TEST_SKIP = re.compile(r"\b(describe|it|test)\.(skip|only)\b|\bx(it|describe)\(|@pytest\.mark\.(skip|xfail)|"
                       r"@unittest\.skip|\bt\.Skip\(|@Disabled\b|@Ignore\b")
MANIFESTS = ("package.json", "requirements.txt", "pyproject.toml", "go.mod", "Cargo.toml", "Gemfile")
DEP_LINE = re.compile(r'^\s*"[@\w./-]+"\s*:\s*"(\^|~|>=|\d|workspace:|npm:|github:|\*)|^\s*[\w.\[\]-]+\s*(==|>=|~=|<=)\s*\d|'
                      r'^\s*[\w-]+\s*=\s*("\^?\d|\{\s*version)|^\s*gem\s+["\']|^\s*(require\s+)?[\w./-]+\.[\w./-]+\s+v\d', re.M)
PROSE_FILE = re.compile(r"\.(md|mdx|txt)$", re.I)
DASH = re.compile("[\u2014\u2013]")
# ponytail: line comments only, by file extension; a real tokenizer if strings that look like comments matter
COMMENT = {re.compile(r"\.(py|rb)$"): re.compile(r"^\s*#(?!!)"),
           re.compile(r"\.([cm]?[jt]sx?|go|rs|java|kt|swift|c|h|cpp|cs)$"): re.compile(r"^\s*(//|/\*)")}
COMMENT_OK = re.compile(r"ponytail:|eslint|biome-ignore|@ts-|prettier-ignore|noqa|type:\s*ignore|pragma|go:|"
                        r"///\s*<reference|^\s*# -\*-")


def new_comments(path, text, old):
    """Comment lines the edit added: lines of the new text that are not in the replaced text."""
    for ext, pattern in COMMENT.items():
        if ext.search(path):
            before = {l.strip() for l in old.splitlines()}
            return [l.strip() for l in text.splitlines()
                    if pattern.match(l) and not COMMENT_OK.search(l) and l.strip() not in before]
    return []


def env_set(name):
    return {r.strip() for r in os.environ.get(name, "").split(",") if r.strip()}


def disabled():
    return env_set("AGENT_GUARD_DISABLE") | (OPT_IN - env_set("AGENT_GUARD_ENABLE"))


def allowed(name, command):
    """True when the rule's flag is set as an env assignment in front of a command, not as loose text."""
    flags = "|".join(filter(None, [f"ALLOW_{name.upper().replace('-', '_')}", LEGACY_FLAGS.get(name)]))
    return bool(re.search(rf"(^|[;&|(]\s*)(\w+=\S*\s+)*({flags})=1\s", command))


def strip_quoted(command):
    """Drop heredoc bodies and message strings so prose inside a commit message does not trip a rule."""
    command = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n\1\b", " ", command, flags=re.S)
    return re.sub(r"(-m|--message|--body|--title)\s+(\"(\\.|[^\"\\])*\"|'[^']*')", r"\1 MSG", command)


def check_pre(payload):
    ti = payload.get("tool_input") or {}
    command = ti.get("command") or ti.get("cmd")
    if isinstance(command, list):
        command = " ".join(str(c) for c in command)
    if not isinstance(command, str) or not command.strip():
        return []
    command = command[:MAX_SCAN]
    off, scan, hits = disabled(), strip_quoted(command), []
    for name, pattern, why in PRE_RULES:
        if name in off or allowed(name, command) or (name in RAW_RULES and READ_ONLY.match(command)):
            continue
        if re.search(pattern, command if name in RAW_RULES else scan, re.I):
            hits.append((name, why))
    return hits


def edited_files(payload):
    ti = payload.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("path") or ""
    parts = [ti[k] for k in ("content", "new_string", "patch", "input") if isinstance(ti.get(k), str)]
    command = ti.get("command")  # Codex sends the apply_patch text here
    if isinstance(command, str) and "*** Begin Patch" in command:
        parts.append(command)
    for e in ti.get("edits") or []:
        if isinstance(e, dict) and isinstance(e.get("new_string"), str):
            parts.append(e["new_string"])
    text = "\n".join(parts)[:400_000]
    if "*** Begin Patch" not in text:
        return [(path, text)] if text else []
    files = [[path, []]]  # judge only the added lines of a patch, per file
    for line in text.splitlines():
        m = re.match(r"\*\*\* (?:Add|Update) File: (.+)$", line)
        if m:
            files.append([m.group(1).strip(), []])
        elif line.startswith("*** Delete File:"):
            files.append(["", []])
        elif line.startswith("+") and not line.startswith("+++"):
            files[-1][1].append(line[1:])
    return [(p or path, "\n".join(added)) for p, added in files if added]


def check_post(payload):
    return [hit for path, text in edited_files(payload) for hit in check_file(payload, path, text)]


def check_file(payload, path, text):
    off, hits = disabled(), []
    if "secrets" not in off and not re.search(r"\.env\.(example|sample|template)$", path):
        for label, pattern in SECRET_RULES:
            m = re.search(pattern, text)
            if m and not PLACEHOLDER.search(m.group(0)):
                hits.append(("secrets", f"Possible {label} written to {path or 'a file'}. Move it to an environment "
                             "variable or secret store, and tell the user to rotate it."))
                break
    if "test-skip" not in off and TEST_FILE.search(path) and TEST_SKIP.search(text):
        hits.append(("test-skip", f"{path} now skips or focuses a test. Fix the code or delete the test on purpose. "
                     "Do not leave a silent skip. Tell the user if it must stay."))
    if ("new-dependency" not in off and os.path.basename(path) in MANIFESTS
            and payload.get("tool_name") != "Write" and DEP_LINE.search(text)):
        hits.append(("new-dependency", f"{path}: a dependency line was added or changed. Check that the standard library "
                     "or an installed package cannot do the job, and say in your report why it is needed."))
    if "prose-dash" not in off and PROSE_FILE.search(path) and DASH.search(text):
        hits.append(("prose-dash", f"{path}: the text has an em dash or en dash. Use a period, a comma, "
                     "or 'to' for ranges."))
    if "code-comment" not in off:
        ti = payload.get("tool_input") or {}
        olds = [ti] + [e for e in ti.get("edits") or [] if isinstance(e, dict)]
        added = new_comments(path, text, "\n".join(str(e.get("old_string", "")) for e in olds))
        if added:
            hits.append(("code-comment", f"{path}: the edit added {len(added)} comment line(s). "
                         "Keep a comment only for a constraint the code cannot show."))
    return hits


def main(argv):
    mode = argv[1] if len(argv) > 1 else ""
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            return 0
        hits = check_pre(payload) if mode == "pre" else check_post(payload) if mode == "post" else []
    except Exception:  # fail open: a broken guard must not block work
        return 0
    if hits and all(name == "code-comment" for name, _ in hits):  # style note: both harnesses read this shape
        note = " ".join(f"agent-guard [code-comment]: {why}" for _, why in hits)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": note}}))
        return 0
    for name, why in hits:
        if mode == "pre":
            print(f"agent-guard [{name}]: {why} Ask the user. If they approve in this conversation, "
                  f"rerun with the prefix ALLOW_{name.upper().replace('-', '_')}=1.", file=sys.stderr)
        else:
            print(f"agent-guard [{name}]: {why}", file=sys.stderr)
    return 2 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
