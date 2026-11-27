# Model, prompt or code

Open this at step 4 of the procedure, and any time you write or edit code that calls a model.

## Who owns the step

Ask these in order. Stop at the first yes.

| Question | Owner | Example |
|---|---|---|
| Does the input already decide the answer? | Code. Keep the model only for inputs code cannot decide. | A record with no text in the field needs no model to say "no topic". |
| Is it a fixed transform: parse, format, export, assign ids, fill a template? | Code. | A user-written message template gets its variables filled. A model never rewrites it. |
| Must the output always contain something? | Model generates, code appends. | Code adds the source link after generation. |
| Must the output never contain something? | Model generates, code filters. | Code drops generated questions the user already asked. |
| Is it judgment over open-ended input? | Model. Improve the prompt. | Classify free-text tags, score how well a result fits a query. |
| Did a real run break a rule the prompt states? | Add a code check for that failure only. | |
| Does the task need to follow leads across unknown paths? | Agent loop with tools and a step limit. | Research a topic across pages you cannot list in advance. |

When you move a step from the model to code, keep the output shape and the prompt version unchanged, so stored rows are not re-run.

## Rules that come with the table

- No keyword lists, score guards or hand-picked category members around a model decision, unless an observed failure needs one. If a rule seems needed, first ask whether the prompt should say it.
- Let the model write its own search queries from good context. Do not hand it fixed query strings.
- Build prompts from runtime context about the user, not from a hardcoded persona. A persona prompt ("write like a founder") made the model invent claims for users who were not founders.
- One constant per enforced limit. The code and the prompt or tool description read the number from it. Derive stage thresholds as fractions of it.
- When users can edit a prompt, lock the output-format part in code and always append it. They edit only the behavior part.
- Know exactly which fields reach the prompt and where that happens. Send only the fields the task needs, never a whole database document.

## Agent shape

Pick the smallest shape that does the job.

| Shape | Use for |
|---|---|
| Script | Fixed transforms with fixed inputs. Repeated steps an agent runs every time, such as exports and downloads. |
| One prompt | A single judgment over one input. |
| Agent loop with tools and a step limit | Open-ended research that must follow leads. Keep code checks for what must hold, for example a quote must come from a page the agent read. |
| Sub-agent per source, one parent author | Research across several independent sources. The parent merges and writes. |
| Separate background agent | Scheduled judgment jobs, such as a nightly ranking. It shares tools with the user-facing agent, not context. |
| Light router in front | Chat or messaging channels. It answers follow-ups in the same conversation and starts a heavy run only when needed. |

Effort placement:

- Put a cheap reject step in front of an expensive pipeline. It decides from the input alone, and marks rejects with a flag, not a fake score.
- Run costly enrichment lazily, on user request, not for every result in the main path.
- Pick a model per sub-agent by task. A small fast model is enough for lookups.
- Give a secondary feature a lighter version of the main agent's tools and limits.
- Run independent steps in parallel.
