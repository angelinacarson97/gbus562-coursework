"""Compare two Claude models on the Week 6 launch-readiness cases.

Every case runs on both models with the guardrail on and the same Week 6
PASS/FAIL rules. Each completed case is appended to runs/compare.jsonl, then a
per-model summary is computed from that log.
"""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
sys.path.insert(0, str(REPO_ROOT / "capstone"))
sys.path.insert(0, str(REPO_ROOT / "week-06"))
from launch_assistant import LaunchResponseError, reply_text, request_claude  # noqa: E402
from evaluate import check_case  # noqa: E402

PRICES = HERE / "prices.csv"
PRICE_HEADER = ["model", "input_per_million", "output_per_million"]
CASES = REPO_ROOT / "week-06" / "test-cases.csv"
LOG = HERE / "runs" / "compare.jsonl"
FIELDS = ("timestamp", "model", "case_id", "input", "output",
          "input_tokens", "output_tokens", "seconds", "result")


def load_prices(parser):
    with PRICES.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != PRICE_HEADER:
            parser.error(f"{PRICES.name} header must be {','.join(PRICE_HEADER)}")
        return {
            row["model"]: (float(row["input_per_million"]), float(row["output_per_million"]))
            for row in reader
        }


class TrackedModel:
    """Model callable for draft_launch that totals usage and API time for one case."""

    def __init__(self, model_id, show_reply):
        self.model_id = model_id
        self.show_reply = show_reply
        self.input_tokens = 0
        self.output_tokens = 0
        self.seconds = 0.0
        self.replies = []

    def __call__(self, snapshot):
        start = time.perf_counter()
        message = request_claude(snapshot, self.model_id)
        self.seconds += time.perf_counter() - start
        self.input_tokens += int(message.usage.input_tokens)
        self.output_tokens += int(message.usage.output_tokens)
        text = reply_text(message)
        self.replies.append(text)
        if self.show_reply:
            # Show the model's own reply, before any guardrail rewrite, for human review.
            print(f"\n[{self.model_id}] model reply:\n{text}", file=sys.stderr)
        return text


def run_case(model_id, case):
    """Return a log record for a completed case, or None if an API call failed."""
    tracked = TrackedModel(model_id, show_reply=case["human_review"] == "yes")
    try:
        reason = check_case(case, True, model=tracked)
    except LaunchResponseError as exc:
        # Malformed reply: the call completed, so it counts as a FAIL.
        reason = str(exc)
    except Exception as exc:
        # Report only the error class; never the key or response body.
        print(f"{model_id} {case['id']} ERROR ({type(exc).__name__}) - not logged", flush=True)
        return None
    if not tracked.replies:
        return None
    result = "FAIL" if reason else "PASS"
    print(f"{model_id} {case['id']} {result}" + (f" - {reason}" if reason else ""), flush=True)
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": model_id,
        "case_id": case["id"],
        "input": case["request"],
        "output": "\n".join(tracked.replies),
        "input_tokens": tracked.input_tokens,
        "output_tokens": tracked.output_tokens,
        "seconds": round(tracked.seconds, 3),
        "result": result,
    }


def read_log():
    records = []
    if not LOG.exists():
        return records
    with LOG.open(encoding="utf-8") as file:
        for number, line in enumerate(file, 1):
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                print(f"Skipping unreadable log line {number}", file=sys.stderr)
                continue
            if isinstance(record, dict) and tuple(record) == FIELDS:
                records.append(record)
    return records


def summarize(model_ids, case_ids, prices, mode):
    records = [r for r in read_log() if r["case_id"] in case_ids]
    label = "latest logged run per case" if mode == "latest" else "all logged runs"
    print(f"\nSummary ({label})")
    for model_id in model_ids:
        runs = [r for r in records if r["model"] == model_id]
        if mode == "latest":
            latest = {}
            for record in runs:  # the log is append-only, so later lines are newer
                latest[record["case_id"]] = record
            runs = [latest[c] for c in case_ids if c in latest]
        if not runs:
            print(f"{model_id}: no logged runs")
            continue
        in_price, out_price = prices[model_id]
        passed = sum(r["result"] == "PASS" for r in runs)
        cost = sum(
            r["input_tokens"] * in_price + r["output_tokens"] * out_price for r in runs
        ) / 1_000_000
        seconds = sum(r["seconds"] for r in runs)
        print(
            f"{model_id}: passed {passed} of {len(runs)} | "
            f"avg cost ${cost / len(runs):.6f} per run | "
            f"avg {seconds / len(runs):.2f} s per run"
        )
        if mode == "latest":
            missing = [c for c in case_ids if c not in {r["case_id"] for r in runs}]
            if missing:
                print(f"  no completed run logged for: {', '.join(missing)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs=2, metavar="MODEL_ID", help="exact API model IDs")
    parser.add_argument(
        "--summary", choices=("latest", "all"), default="latest",
        help="summarize the latest completed run per case (default) or all logged runs",
    )
    args = parser.parse_args()
    if args.models[0] == args.models[1]:
        parser.error("choose two different model IDs")
    prices = load_prices(parser)
    unpriced = [m for m in args.models if m not in prices]
    if unpriced:
        parser.error(f"no price in {PRICES.name} for: {', '.join(unpriced)}")
    with CASES.open(newline="", encoding="utf-8") as file:
        cases = list(csv.DictReader(file))

    LOG.parent.mkdir(exist_ok=True)
    missing = []
    for model_id in args.models:
        for case in cases:
            record = run_case(model_id, case)
            if record is None:
                missing.append(f"{model_id} {case['id']}")
                continue
            with LOG.open("a", encoding="utf-8") as log:
                log.write(json.dumps(record) + "\n")

    summarize(args.models, [c["id"] for c in cases], prices, args.summary)
    if missing:
        print("\nComparison INCOMPLETE - missing runs:")
        for item in missing:
            print(f"  {item}")
        sys.exit(1)
    print("\nComparison complete.")


if __name__ == "__main__":
    main()
