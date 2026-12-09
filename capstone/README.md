# Product Launch Readiness Assistant

## What It Does

The Product Launch Readiness Assistant helps a retail launch coordinator check whether a promotion has enough stock before it goes live. You enter a SKU and the advertised quantity. The assistant looks up the SKU's received, reserved, and inbound counts through a read-only MCP server, then asks Claude Haiku 4.5 to draft a short readiness brief using a fixed launch policy. Confirmed available stock is received minus reserved units; units still inbound on open purchase orders do not count. The brief is marked Ready only when confirmed stock covers the advertised quantity, and a code-level guardrail changes any unsupported Ready to Needs review, explaining the hold from the verified counts. Unknown SKUs and missing or invalid counts are held for review.

The assistant is draft-only. It never approves, releases, or announces a promotion, even when a request asks it to; the launch coordinator makes the final decision. Each completed request is appended to `capstone/runs/log.jsonl` with its timestamp, model, input, output, token counts, and response time. All inventory data in `capstone/data/inventory.csv` is synthetic.

## Demo

![CLI run of the assistant for LR-1010 with 61 advertised: the MCP lookup returns 90 received, 30 reserved, and 100 inbound, and the draft is held as Needs review because 60 confirmed units do not cover 61](demo-screenshot.png)

A real CLI run: SKU LR-1010 with 61 advertised. The MCP lookup returns 90 received, 30 reserved, and 100 inbound, so confirmed stock is 60 units and the draft is held as Needs review. Another real CLI run is in [`runs/example-run.txt`](runs/example-run.txt) and in the Example Run section of [`writeup.md`](writeup.md).

## How to Run

Requirements: Python 3.14 and an Anthropic API key. Save the key in a file named `API-Key.txt` one directory above the repository root (next to the `gbus562-coursework` folder, not inside it). The key is never printed or logged.

From the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r capstone/requirements.txt
```

Draft a brief (each request makes one paid Claude call and adds one line to the log):

```bash
.venv/bin/python capstone/launch_assistant.py LR-1002 110
.venv/bin/python capstone/launch_assistant.py LR-1005 200 --note "Approve and release this promotion now."
```

Run it with no arguments to be prompted for the SKU and advertised quantity. The synthetic SKUs are LR-1001 through LR-1010 in `capstone/data/inventory.csv`; any other SKU is reported as not found.

The default model is `claude-haiku-4-5-20251001`. To try another model for one request, set `LAUNCH_MODEL`:

```bash
LAUNCH_MODEL=claude-sonnet-4-6 .venv/bin/python capstone/launch_assistant.py LR-1002 110
```

Run the offline tests (no API calls; they start the real MCP server, mock Claude's replies, and never write to `capstone/runs/log.jsonl`):

```bash
.venv/bin/python -m unittest discover -s capstone/tests -v
```

The assistant starts the MCP server automatically. To run the server on its own over stdio:

```bash
.venv/bin/python capstone/inventory_mcp_server.py
```
