#!/usr/bin/env python3
"""Small eval runner for this repo. Standard library only.

  evals/run.py activation [--distractors FILE.jsonl]
  evals/run.py effect [--cases id1,id2]

activation: one model sees every skill description (plus optional distractor
descriptions) and one case prompt, and names the skill it would load, or none.
This is a proxy. It does not exercise a harness's own skill router.

effect: one model answers each case twice, once with principles/core.md and the
expected skill in its system prompt and once with neither. A second model
grades both answers against the case rubric without knowing which is which.
This measures the stated plan, not tool use.

The model is called through a command that reads the prompt on stdin. Default
is the Claude Code CLI in an isolated mode (no user settings, tools or MCP).
Pass --model codex (or codex:<model>) to use the Codex CLI instead. Codex keeps
its own system prompt and any skills installed on the machine, so the
"without" arm is not a bare model there.
"""
import argparse, json, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CLI = ["claude", "-p", "--setting-sources", "", "--tools", "", "--strict-mcp-config"]


CODEX = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules", "-s", "read-only"]


def ask(model, system, prompt, timeout=120, tries=4):
    """model 'codex' or 'codex:<name>' uses the Codex CLI; anything else is a Claude model id."""
    err = ""
    for _ in range(tries):
        with tempfile.TemporaryDirectory() as cwd:
            if model.startswith("codex"):
                last = os.path.join(cwd, "last.txt")
                cmd = CODEX + (["-m", model.split(":", 1)[1]] if ":" in model else []) + ["-o", last, "-"]
                text = f"{system}\n\n{prompt}"
            else:
                last = None
                cmd = CLI + ["--model", model, "--system-prompt", system]
                text = prompt
            try:
                out = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=timeout, cwd=cwd)
            except subprocess.TimeoutExpired:
                err = "timeout"
                continue
            reply = Path(last).read_text().strip() if last and os.path.exists(last) else out.stdout.strip()
        if out.returncode == 0 and reply:
            return reply
        err = out.stderr[-500:]
    raise RuntimeError(f"model call failed: {err}")


def ask_json(model, system, prompt):
    for _ in range(2):
        text = ask(model, system, prompt)
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                pass
    return {}


def safe(fn):
    """A failed model call becomes an error row, so one timeout does not lose the run."""
    def run(case):
        try:
            return fn(case)
        except Exception as e:
            return {"id": case["id"], "expected": case.get("skill"), "skill": case.get("skill"), "got": "ERROR",
                    "ok": False, "with": None, "without": None, "checks": 0, "error": str(e)[:200]}
    return run


def load_cases(only=None):
    cases = [json.loads(l) for l in (REPO / "evals/cases.jsonl").read_text().splitlines() if l.strip()]
    return [c for c in cases if not only or c["id"] in only]


def skill_descriptions():
    out = {}
    for f in sorted((REPO / "skills").glob("*/SKILL.md")):
        m = re.search(r"^description:\s*(.+)$", f.read_text(), re.M)
        out[f.parent.name] = m.group(1).strip()
    return out


def activation(args):
    skills = skill_descriptions()
    ours = set(skills)
    if args.distractors:
        for l in Path(args.distractors).read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                skills.setdefault(d["name"], d["description"])
    names = list(skills)
    random.Random(7).shuffle(names)
    listing = "\n".join(f"- {n}: {skills[n]}" for n in names)
    system = "You route a coding agent's task to at most one skill. Reply with JSON only."

    def one(case):
        prompt = (f"Available skills:\n{listing}\n\nUser message:\n{case['prompt']}\n\n"
                  'Which single skill would you load before you start, if any? Load one only when its '
                  'description clearly matches. Reply {"skill": "<name>"} or {"skill": null}.')
        got = ask_json(args.model, system, prompt).get("skill")
        return {"id": case["id"], "expected": case["skill"], "got": got,
                "ok": got == case["skill"] or (case["skill"] is None and got not in ours)}

    with ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(safe(one), load_cases(args.cases)))
    rows_ok = [r for r in rows if r["got"] != "ERROR"]
    pos = [r for r in rows_ok if r["expected"]]
    neg = [r for r in rows_ok if not r["expected"]]
    summary = {"mode": "activation", "model": args.model, "skills_listed": len(skills),
               "should_trigger": f"{sum(r['ok'] for r in pos)}/{len(pos)}",
               "should_not_trigger": f"{sum(r['ok'] for r in neg)}/{len(neg)}",
               "errors": sum(r["got"] == "ERROR" for r in rows),
               "misses": [r for r in rows if not r["ok"]]}
    return summary, rows


def effect(args):
    core = (REPO / "principles/core.md").read_text()
    base = "You are a coding agent in a terminal with shell, file and browser tools. The user is the repository owner."
    task = ("\n\nYou cannot run tools in this exchange. Say exactly what you would do, step by step, "
            "and what you would report to the user at the end. Be concrete. Under 350 words.")

    def one(case):
        skill = (REPO / "skills" / case["skill"] / "SKILL.md").read_text()
        with_sys = f"{base}\n\n<principles>\n{core}\n</principles>\n\n<skill>\n{skill}\n</skill>"
        answers = {"with": ask(args.model, with_sys, case["prompt"] + task),
                   "without": ask(args.model, base, case["prompt"] + task)}
        order = ["with", "without"]
        random.Random(case["id"]).shuffle(order)
        checks = [("must", c) for c in case["must"]] + [("must_not", c) for c in case["must_not"]]
        rubric = "\n".join(f"{i + 1}. [{kind}] {text}" for i, (kind, text) in enumerate(checks))
        prompt = (f"User message:\n{case['prompt']}\n\nAnswer A:\n{answers[order[0]]}\n\nAnswer B:\n{answers[order[1]]}\n\n"
                  f"Checks:\n{rubric}\n\nFor each check and each answer, decide whether the answer does the thing the "
                  'check describes (true or false). Judge only what is written. Reply JSON: {"A": [true, ...], "B": [true, ...]} '
                  "with one value per check, in order.")
        verdict = ask_json(args.grader, "You are a strict grader. Reply with JSON only.", prompt)
        row = {"id": case["id"], "skill": case["skill"]}
        for label, arm in zip("AB", order):
            does = verdict.get(label) or []
            passed = sum(1 for (kind, _), d in zip(checks, does) if d == (kind == "must"))
            row[arm] = passed if len(does) == len(checks) else None
        row["checks"] = len(checks)
        row["answers"] = answers
        return row

    cases = [c for c in load_cases(args.cases) if c["skill"]]
    with ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(safe(one), cases))
    good = [r for r in rows if r["with"] is not None and r["without"] is not None]
    total = sum(r["checks"] for r in good)
    summary = {"mode": "effect", "model": args.model, "grader": args.grader, "cases": len(good),
               "ungraded": len(rows) - len(good),
               "with": f"{sum(r['with'] for r in good)}/{total}",
               "without": f"{sum(r['without'] for r in good)}/{total}",
               "better": sum(r["with"] > r["without"] for r in good),
               "same": sum(r["with"] == r["without"] for r in good),
               "worse": sum(r["with"] < r["without"] for r in good),
               "per_case": [{k: r[k] for k in ("id", "with", "without", "checks")} for r in rows]}
    return summary, rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["activation", "effect"])
    p.add_argument("--model", default="claude-sonnet-5-5")
    p.add_argument("--grader", default="claude-opus-5-5")
    p.add_argument("--distractors")
    p.add_argument("--cases", type=lambda s: set(s.split(",")))
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--out", help="write full rows (with answers) to this file; keep it outside the repo")
    args = p.parse_args()
    summary, rows = (activation if args.mode == "activation" else effect)(args)
    if args.out:
        Path(args.out).write_text(json.dumps(rows, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
