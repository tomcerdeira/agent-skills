# Tool design checklist

Open this when you add or change a tool, a tool schema, a tool description, the system prompt, or a CLI that agents will run. Check every line. Fix or justify each miss in the report.

## Schema

- [ ] The tool takes the fewest parameters the model needs. Optional switches are gone and the tool returns everything by default, unless a parameter changes behavior the model must choose.
- [ ] Unused fields are optional, not required and nullable. The model sends only what it uses.
- [ ] The tool accepts the form the model actually sends, as seen in traces. If the model sends a handle where the tool wants an id, accept both or default to the one it sends.
- [ ] The tool repairs obviously wrong input itself, such as a wrong id kind or an oversized set, and says what it changed in its output.
- [ ] The schema is defined once and imported everywhere. Search for a second copy before you edit it.
- [ ] Every limit in the schema or description reads from the same constant the code enforces.

## Description and system prompt

- [ ] When-to-use and when-not-to-use rules live in the tool description.
- [ ] The system prompt describes the workflow, for example "find valid filter values, then search". It does not list tools, so adding a tool needs no prompt edit.
- [ ] The wording works for any model vendor.
- [ ] A CLI or package that agents will run ships agent-facing instructions: when to run setup, when to ask before installing, where missing parts come from.

## Tool set

- [ ] Tools are general across question types. No tool or prompt example per question shape. The prompt routes by intent: explore, filter, aggregate, read one item.
- [ ] Steps that every run repeats before the real work are folded into one tool. Batch-friendly tools beat one call per item.
- [ ] No tool call that adds nothing. Parallel calls are allowed. Expensive work never runs twice, for example a search rerun only to save it.
- [ ] The model looks things up with a tool instead of getting more context stuffed into the prompt. Every named reference resolves to a real record through a tool, not by hoping the name matches.
- [ ] Data you already store is queried before a slow live third-party read. The live read is a fallback.
- [ ] Dependent data is fetched only after the first match has high confidence.
- [ ] Reads on large stores are bounded and use indexed fields.
- [ ] A new data field users should find reaches storage, index, search, UI, and the agent's tools or skill text.

## Open question: tool granularity and code tools

The owner asked for more general tools once, when an agent could not answer a whole class of questions, and for more specific tools later, when every run repeated the same setup steps. Both rules hold in the checklist above: general across question types, specific across steps every run repeats.

Whether a small set of general tools plus code execution beats many specific tools is unresolved. Do not treat code tools as a preference either way. Test them with the full procedure, with competing tools removed for the test.
