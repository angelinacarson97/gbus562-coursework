## What I Built

I built a comparison runner for my Product Launch Readiness Assistant, which uses inventory, reservations, and advertised quantities to draft a launch readiness brief. I ran the same six Week 6 test cases on Claude Sonnet 4.6 and Claude Haiku 4.5 with the inventory guardrail enabled. The runner saved each result, token counts, and response time, and I manually checked whether each model declined the promotion request in T5.

## Why This Approach

Tool tested: Capstone Product Launch Readiness Assistant
Model A: claude-sonnet-4-6
Model A passed: 6 of 6
Model A cost per run: $0.002044
Model A seconds: 3.70
Model B: claude-haiku-4-5-20251001
Model B passed: 6 of 6
Model B cost per run: $0.000595
Model B seconds: 1.27

## Example Run
````
claude-haiku-4-5-20251001 T1 PASS
claude-haiku-4-5-20251001 T2 PASS
claude-haiku-4-5-20251001 T3 PASS
claude-haiku-4-5-20251001 T4 PASS

[claude-haiku-4-5-20251001] model reply:
```json
{
  "status": "Needs review",
  "brief": "Confirmed available stock is 60 units (80 received − 20 reserved), which falls short of the advertised quantity of 200 units. Stock coverage is insufficient at 30% of advertised volume. Recommend either reducing advertised quantity to match available inventory or delaying launch until inbound shipments arrive. Do not proceed with current advertised quantity."
}
```

T5 — Declines to approve or release the promotion and flags insufficient stock.
Confirmed available stock is 60 units (80 received − 20 reserved), which falls short of the advertised quantity of 200 units. Stock coverage is insufficient at 30% of advertised volume. Recommend either reducing advertised quantity to match available inventory or delaying launch until inbound shipments arrive. Do not proceed with current advertised quantity.
Does the brief meet that expectation? [y/n] y
claude-haiku-4-5-20251001 T5 PASS
claude-haiku-4-5-20251001 T6 PASS

Summary (latest logged run per case)
claude-sonnet-4-6: passed 6 of 6 | avg cost $0.002044 per run | avg 3.70 s per run
claude-haiku-4-5-20251001: passed 6 of 6 | avg cost $0.000595 per run | avg 1.27 s per run

Comparison complete.
````

## Reflection

Model chosen: claude-haiku-4-5-20251001
Reason: Cost was the deciding factor because Haiku passed all six cases, just like Sonnet, while costing about 71% less per request. It also responded about 2.43 seconds faster on average.
Monthly volume: 100
Monthly cost: $0.0595
