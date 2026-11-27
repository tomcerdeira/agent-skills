# Evals

- `cases.jsonl`: one case per line. `prompt` is a user request, `skill` is the skill that should load (or null), `must` and `must_not` are the checks.
- `run.py`: the runner. See its docstring.
- `RESULTS.md`: the last measured numbers and their limits.

Add or change a case whenever a skill's behavior changes. Keep raw model answers outside the repo.
