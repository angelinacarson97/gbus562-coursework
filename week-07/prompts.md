</> Markdown

## Comparison prompt

I want to compare two Claude models for my Product Launch Readiness Assistant so I can decide which one to use based on quality, cost, and speed. First read the README, the assistant code, week-06/evaluate.py, and week-06/test-cases.csv. Tell me which Claude model the assistant currently uses and show me your plan before editing. My proposed comparison is claude-sonnet-4-6 and claude-haiku-4-5-20251001. If the assistant already uses a different model, tell me which one so I can confirm the pair and pricing.

Create a comparison runner in week-07 that accepts the exact API model IDs, runs every Week 6 test case on both models, and reuses the Week 6 PASS/FAIL logic. Keep the assistant's instructions and test inputs consistent across models. Leave prompt caching off. Read the API key from API-Key.txt one directory above the repo. Never print, log, or copy the key.

Create week-07/prices.csv with the exact header
model,input_per_million,output_per_million
and use the standard input and output prices for the confirmed pair. For every completed case, append one JSON line to week-07/runs/compare.jsonl with exactly these fields: timestamp, model, case_id, input, output, input_tokens, output_tokens, seconds, result. Token counts must be integers, seconds must be numeric, and result must be PASS or FAIL. Total the usage and time across all Claude calls made for that case. Only the runner should write to the log, and it must preserve previous runs.

Print each case's result and, for each model, report passed cases as N of M, average API cost per run in dollars using prices.csv, and average seconds per run. Calculate all three figures from the same set of logged runs. Show me the run command and wait for me to review the plan before editing.
