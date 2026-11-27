# Cost pass: <scope>

Goal: <for example "halve the vector store bill" or "stay on the current tier">
Floor: <smallest monthly saving that can move the goal>
Window: <start date> to <end date>, daily data from <invoice, billing export, usage meter>

## 1. Claim check (only when the work started from a claim)

| Claim part | How checked (query, file, meter) | Result: confirmed, false or unmeasurable |
|---|---|---|
| | | |

## 2. Bill breakdown

| Vendor | Meter | Billing model (per unit, flat fee, prepaid, credits) | Status (paying, credits, cancelled, unused, unknown) | List price per item type, vendor's unit, source | Volume in window | Paid $/month | Gross $/month before credits | Top callers |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

Sum check: rows total <$X> against the invoice total <$Y>. Gap <$Z>, explained by <reason>, or "not yet explained", in which case stop here.

## 3. Candidates (ranked by monthly saving)

| # | Change | Vendor and meter it lowers | Downstream steps counted | Behavior change (none, or the trade-off) | $/day | $/week | $/month | Assumptions | Effort | Risk and what it stops guarding | Above floor? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | | | |

Prices marked "unknown" stay unknown. Do not fill them with a guess.

## 4. Owner questions (send in one message)

1. Which of these vendors are on credits, prepaid, flat fee, cancelled or unused?
2. Who owns <recurring cost with no clear user>? Can it go?
3. Which candidates do you want shipped, and which trade-offs do you accept?

## 5. Before and after (one row per shipped PR)

| PR | Shipped on | Meter | Before window | Before $/day paid | After window | After $/day paid | Credits applied | Saving $/month | Status: proven on bill, or check scheduled for <date> |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

Only rows marked "proven on bill" count toward the reported saving.
