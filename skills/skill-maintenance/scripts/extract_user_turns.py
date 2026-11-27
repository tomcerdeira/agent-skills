#!/usr/bin/env python3
"""Pull the user's own typed messages out of local agent session stores. Read-only.

  extract_user_turns.py --out DIR [--since YYYY-MM-DD]

Reads Claude Code sessions (~/.claude/projects/*/*.jsonl, or under CLAUDE_CONFIG_DIR)
and Codex threads (~/.codex/thread_history_1.sqlite and state_5.sqlite, or under
CODEX_HOME, opened read-only). Writes
DIR/turns.jsonl: one line per user message with the tail of the agent text before it.
It drops tool results, system reminders, pasted blocks, sub-agent transcripts, and
sessions that look like a brief written by another agent. `corr` marks messages that
look like a correction or a stated preference. Storage formats change between harness
versions: if the counts look wrong, sample the raw files and fix the parser first.

DIR must be outside any git repository. The output contains private text and, often,
secrets the user pasted into chat. Delete it when the review is done.
"""
import argparse
import glob
import json
import os
import re
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from multiprocessing import Pool

HOME = os.path.expanduser("~")
CLAUDE_DIR = os.environ.get("CLAUDE_CONFIG_DIR") or f"{HOME}/.claude"
CODEX_DIR = os.environ.get("CODEX_HOME") or f"{HOME}/.codex"
STRIP = re.compile(
    r"<(system-reminder|pasted_content[^>]*|command-name|command-message|command-args|"
    r"local-command-stdout|local-command-stderr|local-command-caveat|task-notification|"
    r"user-prompt-submit-hook|bash-input|bash-stdout|bash-stderr|INSTRUCTIONS|environment_context)>"
    r".*?</(system-reminder|pasted_content|command-name|command-message|command-args|"
    r"local-command-stdout|local-command-stderr|local-command-caveat|task-notification|"
    r"user-prompt-submit-hook|bash-input|bash-stdout|bash-stderr|INSTRUCTIONS|environment_context)>",
    re.S,
)
DELEGATED = re.compile(
    r"^\s*(Act as the|You are a |You are an |You are the |# Task|## Task|Your task|<task>|Task:)|"
    r"Nobody answers questions|start no sub-agents|Return a (short|concise) (summary|report)",
    re.I,
)
CORR = re.compile(
    r"\b(no[,.!]|nope|wrong|not what i|don'?t |do not |stop |why did you|why are you|i (said|told|asked)|"
    r"again|still (not|broken|wrong|fail)|revert|undo|simpl|too (complex|much|many|long|verbose)|over-?engineer|"
    r"remove (the|that|this|all)|get rid|unnecessary|instead|actually|rather|should(n'?t| not)|never |always |"
    r"from now on|remember|i (prefer|want|don'?t want|hate|like)|make sure|you (missed|forgot|broke|didn'?t)|"
    r"regression|not working|doesn'?t work|go deeper|dig deeper|are you sure|double.?check|verify|prove|"
    r"mal|est[aá] mal|no funciona|sac[aá]|quiero que|no quiero|por qu[eé]|otra vez|de nuevo|siempre|nunca|mejor)\b",
    re.I,
)


def clean(t):
    t = STRIP.sub("", t or "")
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def emit(rows, src, session, cwd, ts, text, prev, first, interrupted):
    text = clean(text)
    if not text or text.startswith("Caveat:"):
        return
    rows.append({
        "src": src, "session": session, "cwd": cwd, "ts": ts,
        "len": len(text), "text": text[:3000], "prev": (prev or "")[-600:],
        "delegated": bool(first and (DELEGATED.search(text[:1500]) or len(text) > 6000)),
        "after_interrupt": interrupted,
        "corr": bool(CORR.search(text[:1500])),
    })


def claude_file(path):
    rows, prev, first, interrupted, deleg = [], "", True, False, False
    try:
        fh = open(path, errors="replace")
    except OSError:
        return rows
    for line in fh:
        if '"type":"user"' not in line and '"type":"assistant"' not in line:
            continue
        if len(line) > 3_000_000:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("isSidechain") or d.get("isMeta") or d.get("isCompactSummary"):
            continue
        m = d.get("message") or {}
        c = m.get("content")
        if d.get("type") == "assistant":
            if isinstance(c, list):
                txt = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                if txt.strip():
                    prev = txt
            continue
        if d.get("type") != "user":
            continue
        if isinstance(c, str):
            text = c
        elif isinstance(c, list):
            if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                continue
            text = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
        else:
            continue
        if "[Request interrupted" in text:
            interrupted = True
            continue
        if text.startswith("This session is being continued") or "<command-name>" in text and len(clean(text)) == 0:
            continue
        n = len(rows)
        emit(rows, "claude", d.get("sessionId"), d.get("cwd"), d.get("timestamp"), text, prev, first, interrupted)
        if len(rows) > n:
            if first:
                deleg = rows[-1]["delegated"]
            rows[-1]["delegated"] = deleg
            first, interrupted, prev = False, False, ""
    return rows


def codex_rows():
    rows = []
    if not os.path.isfile(f"{CODEX_DIR}/thread_history_1.sqlite"):
        return rows
    state = sqlite3.connect(f"file:{CODEX_DIR}/state_5.sqlite?mode=ro", uri=True)
    meta = {r[0]: r[1:] for r in state.execute("select id,cwd,source,thread_source,agent_role from threads")}
    db = sqlite3.connect(f"file:{CODEX_DIR}/thread_history_1.sqlite?mode=ro", uri=True)
    cur = db.execute(
        "select thread_id,created_at_ms,item_type,item_json from thread_items "
        "where item_type in ('userMessage','agentMessage') order by thread_id,rollout_ordinal")
    last, prev, first, deleg = None, "", True, False
    for tid, ms, typ, js in cur:
        if tid != last:
            last, prev, first, deleg = tid, "", True, False
        try:
            d = json.loads(js)
        except ValueError:
            continue
        if typ == "agentMessage":
            prev = d.get("text") or prev
            continue
        text = "\n".join(b.get("text", "") for b in d.get("content", []) if isinstance(b, dict))
        cwd, source, tsrc, role = meta.get(tid, ("", "", "", None))
        sub = bool(role) or "subagent" in (source or "") or (tsrc or "") in ("subagent", "guardian_review", "agent_created_thread") or source == "exec"
        ts = datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat()
        n = len(rows)
        emit(rows, "codex", tid, cwd, ts, text, prev, first, False)
        if len(rows) > n:
            if first:
                deleg = rows[-1]["delegated"] or sub
            rows[-1]["delegated"] = deleg
            first, prev = False, ""
    return rows



def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--since", default="", help="keep messages on or after this date")
    args = ap.parse_args()
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)
    inside = subprocess.run(["git", "-C", out_dir, "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True)
    if inside.stdout.strip() == "true":
        sys.exit("Refusing to write session text inside a git repository. Pick a folder outside any repo.")
    files = glob.glob(f"{CLAUDE_DIR}/projects/*/*.jsonl")
    with Pool(8) as pool:
        parts = pool.map(claude_file, files, chunksize=20)
    rows = [r for part in parts for r in part] + codex_rows()
    rows = sorted((r for r in rows if (r["ts"] or "") >= args.since), key=lambda r: r["ts"] or "")
    with open(os.path.join(out_dir, "turns.jsonl"), "w") as out:
        for r in rows:
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
    own = [r for r in rows if not r["delegated"]]
    print(f"{len(rows)} messages, {len(own)} typed by the user, {sum(r['corr'] for r in own)} look like feedback, "
          f"{sum(r['after_interrupt'] for r in own)} follow an interrupt -> {out_dir}/turns.jsonl")


if __name__ == "__main__":
    main()
