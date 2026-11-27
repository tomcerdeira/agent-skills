# Eval comparison: <change name>

Copy this file next to the change, fill it, and paste the filled tables into the report.

## Goal

| Metric | Target | Baseline (old) | New |
|---|---|---|---|
| Cost per run | | | |
| Median wall time | | | |
| Slowest wall time | | | |
| Results found | | | |
| Wrong results | | | |
| Tool failures per run | | | |

## Setup

- Change under test (one per round):
- Old version (commit, prompt version, model, effort):
- New version (commit, prompt version, model, effort):
- Input set file and ids:
- Answer key (raw source records or human labels, never earlier model verdicts):
- Runs per input:
- Estimated cost of this round:

## Path exercised

| Input id | Calls to the new tool or branch | Competing tools available? |
|---|---|---|
| | | |

If any row shows 0 calls, the round does not test the approach. Fix the setup and rerun.

## Per input

| Input id | Same results | Extra results | Wrong results | Lost results | Old time | New time | Old cost | New cost | Old tool calls | New tool calls | Failures (old / new) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | |

Same, extra, wrong and lost are counted against the baseline output, checked against the answer key.

## Tool sequence diffs

For each input where the sequence changed, list old and new tool calls in order and note which steps were added, removed or repeated.

## Outputs read

At least three inputs, with a one-line note on each real output.

## Previous rounds

| Round | Date | Cost per run | Median time | Wrong results | Note |
|---|---|---|---|---|---|
| | | | | | |

## Verdict

Ship, run another round, or close. Name the numbers that decide it. If the goal did not move over the last two or three rounds, propose closing.
