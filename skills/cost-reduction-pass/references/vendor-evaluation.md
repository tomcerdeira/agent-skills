# Evaluating a vendor or external service

Open this when you choose a new vendor, switch providers, or move infrastructure to another platform for cost or speed. The evidence here is thin, about 6 units. Use only these rules and do not add general procurement advice.

1. Reuse what already runs. Check whether a deployed endpoint, existing store, cache or current vendor already does the job. Check whether the vendor's SDK already keeps the state you plan to build.
2. Price both sides. Write what the job costs now and what it would cost after the move, from real usage, list prices per item type in the vendor's unit, and the way each contract bills: per unit, flat fee, prepaid, or credits.
3. Test the cheapest configuration first, for example a smaller machine or the lowest tier. It may give the same gain.
4. Trial on a throwaway branch and PR with real runs. For a CI or build provider, push an empty commit to check cache reuse, and push a deliberate failing probe to confirm the new setup rejects broken code. Compare cost and speed with the current setup.
5. If the trial does not show the gain, postpone the switch and close the trial PR.
6. Get facts from the vendor's dashboard, CLI, API or docs before you contact support. Ask the owner before any contact with the vendor, and before any live test that spends money.
7. For a rate-limited vendor, find the limits in headers or a usage endpoint. If the limits are not documented, probe at rising rates until the first 429, then set production below it. Plan a fallback provider before you depend on one.
