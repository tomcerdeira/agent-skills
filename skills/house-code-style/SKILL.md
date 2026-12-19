---
name: house-code-style
description: The owner's house style for new backend code, mainly TypeScript. Feature folders with the same layers inside, thin routes, service and repository classes with one exported instance, no barrel files, names that say what a thing does, typed errors. Use when you start a new project, service or feature folder, when you add a new service or repository class, or when asked to "match my structure". Do not use for one more endpoint or a small edit inside an existing feature (copy the nearest sibling), or to restructure existing code (use behavior-preserving-refactor), and do not apply it in a repo that already has another layout.
---

# House code style

These are the owner's preferences for code the owner owns. They come from the owner's corrections between 2024 and 2026.

## First: does this repo already have a layout?

Read the repo's `AGENTS.md` and look at two existing features.

- The repo has an established layout that differs: follow the repo. Stop here and copy the closest sibling.
- The repo follows this style, or it is new: use the rules below.
- The repo follows this style in part: use the rules for new code. Do not move old code unless the owner asked.

## 1. One folder per feature, the same layers inside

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
  shared/            code two or more features use
```

- `shared/` never imports from `features/`.
- A feature that needs another feature calls that feature's service. It never reads the other feature's storage.
- Create a layer folder only when it has a file. An empty folder is noise.
- Merge a feature too small to stand alone. Split one that does several jobs.
- A provider client goes where the other provider clients live, one folder per provider.

## 2. Thin routes

A route handler does four things: parse, validate, apply middleware, call one service method.

- No business logic, no database call and no model call in a route.
- Do not pass the HTTP request object down. Pass plain values.
- Middleware that every route of a router needs goes once on the router.
- Server logic goes in the backend the frontend already uses, not in a new frontend route.

## 3. Class, with one instance exported at the bottom

Write each service and repository as a class. Export one instance at the bottom of the file. Do not export the class.

```ts
import { invoiceRepository } from "../persistence/invoice.repository";
import { InvoiceNotFoundError } from "../models/invoice.errors";
import type { Invoice } from "../models/invoice.types";

class InvoiceService {
  private readonly repository = invoiceRepository;

  async markPaid(invoiceId: string): Promise<Invoice> {
    const invoice = await this.findOrThrow(invoiceId);
    return this.repository.update(invoiceId, { ...invoice, status: "paid" });
  }

  private async findOrThrow(invoiceId: string): Promise<Invoice> {
    const invoice = await this.repository.findById(invoiceId);
    if (!invoice) throw new InvoiceNotFoundError(invoiceId);
    return invoice;
  }
}

export const invoiceService = new InvoiceService();
```

- Callers import `invoiceService`. Nobody calls `new InvoiceService()` in a route.
- A dependency that every method uses is a class property.
- Break a long method into named private step methods.
- No dependency container, no base class and no interface until two real implementations exist. A class used this way is layout, not abstraction.
- A test that needs a fake repository mocks the module of the instance.

## 4. Files and imports

- No barrel files. Do not create an `index.ts` that only re-exports. Import each symbol from the file that defines it. One exception is a published package entry point.
- Make a new file for code that two consumers share, or for a file far past normal size. Inside one module, organize with named functions or methods first.
- Types live in `models/`. Pure functions live in `helpers/`. Values live in `constants.ts`.

## 5. Names

- Name a parameter or flag for its effect: `skipCache`, not `forceNew`.
- Name a constant for its purpose: `SEARCH_INPUT_DEBOUNCE_MS`, not `DEBOUNCE`.
- Use short verbs for methods: `normalize`, `deduplicate`, `buildReview`.
- Name an auth artifact for what it is: a token in a stateless API is not a session.
- Keep one naming convention per codebase. Wire fields are `snake_case`.
- A value mirrored from another service keeps that service's name.

Name each numeric guard by what happens at the limit:

| Suffix | At the limit |
|---|---|
| `_LIMIT` | The call is rejected or cut, with a message |
| `_BOUND` | The value is clipped and shown as approximate |
| `_CEILING` | A safety stop that should never be reached |
| `_TIMEOUT_MS` | The wait ends |
| `_MAX_CHARS` | The text is cut |

Never use `_CAP`. The suffix table comes from one source, so treat it as a default.

## 6. Errors and config

- Throw a typed error that names the failing dependency or record. One shared handler turns typed errors into responses.
- Store an explicit failure status on a record that a background step processes.
- Do not match on error text from a service you control. Make it return structured fields.
- Do not drop schema validation to get past a type error. Challenge each `any` and `unknown`.
- HTTP status codes and repeated literals are named constants.
- An env var is only for a secret or a per-environment value. Validate all of them once at startup, and fail with the name of the missing one.

## 7. Make the rule hard to forget

When every new item must follow a rule to work (register a route, register a job, use the status constants), do not rely on a doc.

- Derive it from structure, for example one registry file that the app reads.
- Or add a check that fails when the rule is broken and needs no test file, such as a type, a lint rule or a startup assertion. Use a committed test only where a break costs money, security or data, or when asked.

## Before you report

Check the new code against this list and say the result in one line each:

1. Which layout you followed: this one, or the repo's own.
2. No route holds logic or a storage call.
3. Each new service and repository exports one instance and not the class.
4. No new `index.ts` re-export file.
5. Each new limit and flag has a name that says its effect.
