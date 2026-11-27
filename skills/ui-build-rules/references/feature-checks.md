# Feature checks

Open this at step 2 of the procedure, before you build a new feature or a new view. Each check rests on one or two of the owner's decisions, so treat them as questions to answer in the plan, not hard rules.

1. Does it overlap an existing feature? Then extend that one instead of adding a parallel one.
2. Does the first version deliver its core value for real, not as a simulation or a faked UI? If a dependency is not merged yet, stack the branch on it instead of faking the data.
3. Does it state a limitation? Write down why the limit exists. Remove it if it is only a shortcut.
4. Is any derived value shown in two places? Compute it once and read it in both.
5. Can the user get back to everything they create, from the main navigation?
6. Is every action tracked on every path, including actions an agent takes for the user, tagged by origin? Are agent writes to shared data tagged with their source?
7. Do admins get an action for routine work instead of hand-made database rows, and a way to see, trigger and test items made in the background? When an admin acts for a user, does the user's own state stay untouched?
8. Are suggestions computed in the background ahead of time, with the best few kept and none padded to fill a count?
9. Does a restriction hide exactly what it names, no more and no less?
10. Is the flow the shortest one? A short create form is one view, not a wizard. Pick sensible defaults instead of asking.
