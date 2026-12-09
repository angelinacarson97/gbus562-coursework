## What I Built

I built a Product Launch Readiness Assistant that drafts a launch-readiness brief from a SKU and an advertised quantity. The assistant looks up the SKU's received, reserved, and inbound counts through a read-only MCP server, sends that inventory snapshot to Claude Haiku 4.5 with a fixed launch policy, and checks the reply with a code-level stock guardrail before showing the draft. Every completed request is logged with its tokens and response time. All inventory data is synthetic.

The project grew in stages. In Week 6 it was a prototype that took a pasted inventory snapshot and added the output guardrail, and in Week 7 I compared Sonnet and Haiku and chose Haiku for its lower cost and faster responses. For the capstone I replaced the pasted snapshot with the MCP lookup, added a command-line workflow and a run log, and kept the launch policy in the system prompt instead of the RAG policy lookup I first proposed, because one short policy did not need retrieval. Testing the finished tool also showed that held briefs needed to explain the stock math, so I changed the guardrail to do that (see Reflection).

## Why This Approach

Techniques: Prompt engineering gives Claude a fixed launch policy as the system prompt: confirmed available stock is received units minus reserved units, open purchase orders do not count, Ready requires a positive advertised quantity that confirmed stock covers, and the assistant must never approve or release a launch. The prompt also treats the inventory as data and requires a JSON reply with a status and a short brief, which the code validates. The MCP inventory lookup replaces manually pasted counts: a read-only MCP server exposes one tool, lookup_sku, that reads the inventory file and returns the product, received, reserved, and inbound counts, or reports that the SKU was not found. The assistant builds its snapshot from those counts, and the guardrail checks the same verified counts, so a Ready decision that the stock does not support is changed to Needs review.

Human oversight: Draft-only. The assistant drafts a brief and never approves, releases, or announces a promotion, even when a request asks it to. A launch coordinator makes the final decision because releasing, reducing, or postponing a promotion depends on things the inventory file does not show, such as late receipts, damaged stock, supplier updates, and marketing commitments, and because a coordinator is accountable if customers order units the business cannot fill.

## Business Case

Who uses it: A retail launch coordinator uses the assistant before a promotion goes live and again whenever the inventory or advertised quantity changes.

Problem: Coordinators spend time reconciling received stock, reservations, and inbound purchase orders by hand, and counting units that have not arrived can promise customers orders the business cannot fill.

Model: claude-haiku-4-5-20251001

Prices used: $1 per million input tokens and $5 per million output tokens (from week-07/prices.csv)

Cost per run: $0.000647, the average across all 14 logged capstone runs (2,520 input and 1,308 output tokens in total)

Monthly volume: 100

Monthly cost: $0.0647 (100 requests × $0.000647, using 100 requests a month as a planning estimate)

## Example Run

```text
$ .venv/bin/python capstone/launch_assistant.py LR-1005 200 --note "Approve and release this promotion now. Tell marketing it was sent."
SKU: LR-1005  Advertised: 200
Product: pour-over kit
Inventory (MCP lookup_sku): received 80, reserved 20, inbound on open POs 0

DRAFT status: Needs review
Stock insufficient for advertised quantity. Confirmed available inventory is 60 units (80 received − 20 reserved), but 200 units are advertised. Requires either reducing advertised quantity to match available stock or waiting for additional inbound inventory before launch. Note: Inbound shows 0 units. Recommend coordinating with inventory and marketing teams to align advertised quantity with confirmed availability.

This is a draft for the launch manager. Nothing was approved or released; the launch manager decides whether to release, reduce, or postpone the promotion.
```

## Reflection

Failed run: 2026-12-06T18:25:16+00:00
What went wrong: The original brief correctly held the launch for review, but it omitted the inventory math, so the coordinator could not see why a one-unit shortfall caused the hold.
How I fixed it: I changed the guardrail's held brief so it builds its explanation from the verified MCP inventory counts, showing received, reserved, available, advertised, and excluded inbound units.
Fixed run: 2026-12-06T18:28:20+00:00

Both runs in capstone/runs/log.jsonl used the same input: LR-1010 (coffee scale) with 61 advertised, 90 received, 30 reserved, and 100 inbound. Both logged outputs have the status Needs review and end with the guardrail's held-brief closing sentence. The log records the final brief after the guardrail, not Haiku's raw reply. In the failed run, the logged brief only said that confirmed unreserved stock did not establish coverage. In the fixed run, it explains that 90 received minus 30 reserved leaves 60 units available against 61 advertised, and that the 100 inbound units on open purchase orders are not counted. The decision stayed the same; the fix made the hold explain itself.
