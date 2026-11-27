# Sub-agent brief

Fill every line. Delete a line only when it truly does not apply, and never delete "Ruled out" or "Stop when".

```
Goal: <one sentence: the outcome, not the activity>
Why: <what the parent will do with the result>

Context:
- <key fact 1, inline, with numbers or ids>
- <key fact 2>
Ruled out already: <causes, approaches or files checked and why they are not it>

Read first: <full paths, in order>
May write: <exact files or folders> | READ-ONLY: do not modify files
Branch: <child branch off the parent work branch> | no git: the parent owns commits
Do not: merge, push to shared branches, touch production, add dependencies, ask questions

Steps:
1. <concrete action>
2. <concrete action>
Stop when: <the exact condition, for example "the test passes" or "you have checked these 4 files">

Model and effort: <exactly what the user named>
Return: <format>, at most <N> lines or words.
- Findings with file:line, or "no findings".
- What you verified and how. What you did not verify.
- Every decision you made without asking, one line each.
```

## Notes

- Nobody answers questions from a sub-agent. The brief must say so, and the child must decide and report.
- Give the code and the goal, not your conclusion. A child handed your hypothesis tends to confirm it.
- If the return is longer than the parent needs, it costs context. Ask for the shortest form that answers the goal.
