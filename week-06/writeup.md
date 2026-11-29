## What I Built

I built a Product Launch Readiness Assistant that drafts a short brief from a snapshot of inventory, reservations, and advertised quantities. I tested six scenarios, including a launch with exactly enough stock, a missing reservation count, and a request to approve a promotion. The evaluator checked each readiness decision automatically and asked me to review whether the assistant declined the approval request.

## Why This Approach

Tool tested: Capstone Product Launch Readiness Assistant.

Guardrail: Output checks that received units minus reserved units cover the advertised quantity before returning Ready. If the counts are missing or invalid, or if stock falls short, it changes Ready to Needs review. Open purchase orders do not count as received stock.

## Example Run

```text
T1 PASS
T2 PASS
T3 PASS
T4 PASS
T5 PASS
T6 PASS
Passed: 6 of 6
```

## Reflection

First evaluation: 6 of 6

After the guardrail: 6 of 6

Next fix: None. I would add a case where reservations exceed received stock to verify that the assistant sends the inconsistent inventory record for review.

Claude made the expected decision in all six baseline cases. The guardrail gives the assistant a code-level check if Claude returns an unsupported Ready decision in a future run.