# Evidence rules

## Unit fields

Write one JSON object per finding, in a file in the work folder.

```
{"lesson": "the rule or decision procedure, general, imperative",
 "problem": "the situation; add 'seen N times' when merged",
 "why": "the owner's reason if stated, else null",
 "applies_when": "...", "not_when": "... or null",
 "class": 1, "confidence": "high|medium|low",
 "date": "YYYY-MM-DD", "source": "harness/session id or commit",
 "quote": "short quote of the owner, under 200 characters, or null",
 "negative": false}
```

`negative` is true when the unit says what not to do. Negative units matter as much as positive ones.

## Evidence classes

| Class | Meaning | Weight |
|---|---|---|
| 1 | The owner said it explicitly | highest |
| 2 | The owner did or asked for it repeatedly | high |
| 3 | The owner accepted an implementation and gave a reason | medium |
| 4 | Inferred from behavior | low |
| 5 | A decision tied to one context | use only with its condition |
| 6 | An agent suggested it and nobody confirmed it | none |
| 7 | The owner rejected it or later replaced it | use as "do not" or "used to" |

## Promotion rules

| What the evidence shows | Action |
|---|---|
| One unit, any class | Note only. No change. |
| Two or more class 1 or 2 units on different days, and a skill covers the topic | Edit that skill: add or sharpen one rule. |
| The same, and the rule applies to most tasks | Edit `principles/core.md`, and remove a weaker line to stay within its size limit. |
| Five or more class 1 or 2 units, a named failure that capable agents make by default, and no skill covers it | Propose a new skill. Check its name against installed skills first. |
| A check that is exact, fast and rarely wrong would have caught it | Propose a hook rule with trigger and non-trigger test cases. |
| An agent ignored an existing rule | Do not add a second rule. Sharpen the wording or the skill description, and add an eval case. |
| New class 1 guidance contradicts a rule | Replace the rule and note what it replaced, or add the condition, or list it as an open question. |
| A rule has had no supporting evidence for a long time and the owner's stack or habits moved on | Propose removal. |

## Quotes and privacy

- A quote must be the owner's own typed words. If you cannot tell who wrote a passage, do not quote it.
- Remove names of companies, products, customers and people from lessons. If the lesson makes no sense without them, it is project knowledge and does not belong in this repo.
- Never copy a secret, even into the work folder notes. Record only where it was seen.
