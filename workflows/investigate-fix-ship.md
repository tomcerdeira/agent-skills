# Investigate, fix, ship

For a bug or regression. Skip it for a typo or a one-line fix with an obvious cause.

**Inputs.** The report in the user's words, the exact failing case (URL, record, account, input), and the environment where it fails.

| Stage | Skill | Output handed on | Owner decides |
|---|---|---|---|
| 1. Diagnose | `root-cause-debugging`, steps up to the tested hypothesis | Cause, evidence, proposed fix, other places with the same pattern | Go to fix, unless the request already said "fix" |
| 2. Fix | `root-cause-debugging`, remaining steps | A change that fixes the class of bug, with a regression test from the real input | |
| 3. Prove | `prove-it-works` | The real flow driven on a preview or locally, with the user's failing case passing | |
| 4. Report risk | `ship-readiness` | Confidence, what could regress, what was not tested, rollback | Go to merge |
| 5. Merge and deploy | `ship-readiness` | Merged PR, deploy that contains the change | |
| 6. Recheck | `prove-it-works`, post-deploy part | The flow checked in production, then metrics against a baseline after hours and after a day | |
| 7. Close | `delegation-briefs`, close-out part | Pending items, links, scheduled checks and temporary resources removed | |

**Parallel.** In stage 1, checking recent changes and diffing against a working reference can run as two read-only sub-agents. In stage 2, the sibling audit can run beside the fix.

**Stop early when** the request says "investigate", "look into" or "why": finish stage 1 and report.

**Done when** the failing case passes in production, the post-deploy recheck is clean or its findings are reported, and nothing temporary is left running.
