# Code-shape review criteria

Open this at step 9, before you report. Check each item against the whole diff. These are the owner's preferences, drawn from the owner's corrections between 2024 and 2026. Where the repo already follows a different convention, the repo wins.

## Reuse and duplication

- For each new helper, constant, component, endpoint or client in the diff, search the repo for an existing one first. Search by behavior words, not only by name. Say in the report what you searched.
- After you switch callers to an existing helper, delete the copy the switch made redundant, in the same slice.
- Two functions, endpoints or components that do the same job with small differences become one with a parameter or a type field. First diff what they do on bad input and which base URL or config they use. If they differ on purpose, keep both and note why.
- A rule every caller needs, such as an environment guard, auth or debug capture, goes once at the shared layer, not in each caller.
- A shared change reaches every sibling path, such as all similar pages or all handlers of the same kind.

## Moving parts and abstractions

- Ask "is this necessary? why?" of every state variable, URL param, cache, retry branch, wrapper, hook, queue and workflow in the diff. Answer with a concrete call site. Delete what has no answer.
- Count the real implementations that exist today. With one, write it plainly, with no base class, interface, factory, builder or container. With two or more, add the smallest shared shape that prevents real mistakes, such as a name field, a registry key or one small interface, and register them in one place.
- If a layer only forwards calls to another layer, delete it, or justify it against a written goal of the refactor.
- A class used as a module (a service with one exported instance) is layout, not abstraction. It does not count against the rule above.
- Do not shape code for future callers on your own. If you think a second case is coming, say so in the report. The owner sometimes names future callers personally, and then the owner wants a generic name and parameter shape, still without inheritance.
- A tuned constant is not a fix for correctness. Replace fixed lookback windows, arbitrary batch caps and sleeps with a real condition or key. A safety cap on a paid fan-out job is fine as a guard.

The owner's view on abstractions changed. Until about 2025 the owner's reviews asked for builder and factory patterns, abstract validator classes and future-proof interfaces. From 2026-04 the owner cut them: pass-through layers in 2026-05, a DI container replaced by plain module instances in 2026-08, and over 30 removal PRs in 2026-11. The current rule is the count above. Over the same period the owner's folder layout got stricter, so do not read this as "less structure".

## Comments

- Delete comments by default. Names and small functions explain the code.
- Keep a comment only for a constraint the code cannot show and whose violation breaks something: an ordering, idempotency, a security boundary, a provider quirk, a compatibility contract. Trim it to one line. It says why, never what.
- These are not comments for this rule: lint and type directives, generated-file banners, and a tagged marker that names a deliberate shortcut and its upgrade path.
- Never leave code commented out.

## Files and imports

- No barrel files in TypeScript or JavaScript. An `index.ts` that only re-exports gets deleted, and callers import each symbol from the file that defines it. The owner rejected barrels at least 4 times, and in one repo they made the typecheck hang. One exception is inferred, not in the evidence: a published package entry point.
- Make a new file for code shared by two consumers, or for a file far past normal size. Inside one module, organize with named functions or methods first.
- Split a very large file by topic, one section per slice.

## Layout (the owner's preference for backends the owner owns)

The owner prefers one folder per feature, with the same layer folders in each:

```
src/
  features/
    <feature>/
      models/        types, DTOs, schemas
      persistence/   the only code that talks to storage
      services/      business logic, no storage knowledge
      routes/        parse, validate, apply middleware, delegate
      helpers/       pure functions
      constants.ts
  shared/            never imports from features/
```

- A feature that needs another one calls that feature's service.
- Route handlers stay thin: no business logic, no database or LLM calls, no request object passed down.
- Middleware every route in a router needs goes once on the router.
- Merge a feature too small to stand alone. Split one that does several jobs.
- In the owner's TypeScript services the owner writes each service and repository as a class and exports one instance at the bottom (`export const fooService = new FooService()`), not the class. This is the owner's house style, not a general rule.
- When the repo has a different established layout, follow the repo.

## Other checks

- One source of truth for each fact. No pasted copy of a shared value with a "matches X" comment. Repeated literals and HTTP status codes go in named constants.
- Names say what a thing does: `skipCache`, not `forceNew`. A limit is named for what happens at the limit.
- Do not drop schema validation to get past a type error. Challenge each `any` and `unknown`.
- Prefer the framework, the platform and the project's own component library over a new library or a hand-rolled version.
- The diff deletes more lines than it adds, or the report explains why not.
