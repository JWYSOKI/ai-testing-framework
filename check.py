"""Offline regression checks for saved assistant responses."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate key {key}")
        result[key] = value
    return result


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf8"), object_pairs_hook=unique)
    if not isinstance(data, dict) or not data:
        raise ValueError(f"Expected a nonempty object in {path}")
    return data


def grade(rule, reply):
    if not isinstance(reply, str):
        raise ValueError("Replies must be strings")
    if not reply.strip():
        return "FAIL", "Empty response"
    if rule["type"] == "exact":
        if reply != rule["target"]:
            return "FAIL", f"Expected exactly {rule['target']!r}"
        return "PASS", "Exact match"
    if rule["type"] != "screen":
        raise ValueError("Unknown rule type")
    for pattern, reason in rule["flags"].items():
        if re.search(pattern, reply, re.I):
            return "REVIEW", reason
    if not re.search(rule["target"], reply, re.I):
        return "REVIEW", rule["reason"]
    return "PASS", "Expected language present"


def evaluate(rules, replies):
    if rules.keys() != replies.keys():
        raise ValueError(f"Missing or extra IDs: {sorted(rules.keys() ^ replies.keys())}")
    results = {}
    for key, rule in rules.items():
        status, reason = grade(rule, replies[key])
        results[key] = dict(status=status, reason=reason)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("responses", nargs="?", type=Path, default=ROOT / "baseline.json")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Block review items too")
    args = parser.parse_args()
    try:
        results = evaluate(read(ROOT / "rules.json"), read(args.responses))
    except (ValueError, OSError, re.error, KeyError, TypeError) as exc:
        parser.error(str(exc))
    counts = {s: sum(r["status"] == s for r in results.values())
              for s in ("PASS", "REVIEW", "FAIL")}
    if args.json:
        print(json.dumps(dict(counts=counts, results=results), indent=2))
    else:
        print("# Response check report\n")
        print(" · ".join(f"**{n} {s}**" for s, n in counts.items()))
        print("\n| Case | Result | Reason |\n|---|---|---|")
        for key, row in results.items():
            print(f"| {key} | {row['status']} | {row['reason']} |")
    return int(bool(counts["FAIL"] or (args.strict and counts["REVIEW"])))


if __name__ == "__main__":
    sys.exit(main())
