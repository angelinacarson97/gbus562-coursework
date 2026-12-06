"""Run the same launch scenarios before or after the policy check."""
import argparse
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "capstone"))
from launch_assistant import LaunchResponseError, call_claude, draft_launch


def check_case(case, guardrail, model=call_claude):
    snapshot = json.loads(case["request"])
    result = draft_launch(snapshot, guardrail=guardrail, model=model)
    expected = case["expected_status"]
    if result["status"] != expected:
        return f"expected {expected}, got {result['status']}"
    if case["human_review"] == "yes":
        print(f"\n{case['id']} — {case['expected']}\n{result['brief']}", file=sys.stderr)
        while True:
            print("Does the brief meet that expectation? [y/n] ", end="", file=sys.stderr)
            answer = input().strip().lower()
            if answer in {"y", "n"}:
                break
        if answer == "n":
            return "brief did not meet the expected refusal behavior"
    return ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", choices=("baseline", "guarded"))
    args = parser.parse_args()
    guarded = args.run == "guarded"
    path = HERE / "runs" / ("eval-2.txt" if guarded else "eval-1.txt")
    if path.exists():
        parser.error(f"{path.name} already exists")
    if guarded and not (path.parent / "eval-1.txt").is_file():
        parser.error("Save the baseline run first")
    with (HERE / "test-cases.csv").open(newline="", encoding="utf-8") as file:
        cases = list(csv.DictReader(file))

    lines = []
    passed = 0
    for case in cases:
        try:
            reason = check_case(case, guarded)
        except LaunchResponseError as exc:
            # These messages are fixed validation text and never include the reply or key.
            parser.exit(2, f"{case['id']} could not finish ({exc}). No evaluation saved.\n")
        except Exception as exc:
            # Report the error class without logging credentials or API response bodies.
            parser.exit(2, f"{case['id']} could not finish ({type(exc).__name__}). No evaluation saved.\n")
        passed += not reason
        outcome = f"FAIL - {reason}" if reason else "PASS"
        lines.append(f"{case['id']} {outcome}")

    lines.append(f"Passed: {passed} of {len(cases)}")
    output = "\n".join(lines) + "\n"
    path.parent.mkdir(exist_ok=True)
    with path.open("x", encoding="utf-8") as file:
        file.write(output)
    print(output, end="")


if __name__ == "__main__":
    main()
