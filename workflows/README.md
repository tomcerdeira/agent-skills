# Workflows

A workflow chains skills for a task with several stages. Use one only when the task really has those stages. A one-file fix needs no workflow.

Each workflow lists its inputs, the stages with the skill for each, what each stage hands to the next, what can run in parallel, where the owner must decide, and when it is finished.

| Workflow | Use it for |
|---|---|
| [investigate-fix-ship.md](investigate-fix-ship.md) | A bug or regression, from report to verified in production |
| [audit-prioritize-remediate.md](audit-prioritize-remediate.md) | A cleanup, cost, or quality pass over existing code or infrastructure |
| [explore-spec-build.md](explore-spec-build.md) | A new feature or a redesign, from idea to merged PR |
