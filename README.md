# Automated AI response testing

A Python command-line tool for checking saved customer support replies before release. It runs offline with Python 3.9+ and the standard library.

[Sample report](REPORT.md) · [Test records and rules](rules.json) · [Unit tests](test_check.py)

## What changed after review?

| Input | Pass | Review | Fail |
|---|---:|---:|---:|
| Original examples | 14 | 1 | 2 |
| Edited reference replies | 17 | 0 | 0 |

The original replies contain two formatting errors and one claim worth checking. The edited baseline changes only those three replies. These counts measure rule matches on fixed examples. They do not measure a model upgrade.

| Case | Original behavior | Correction |
|---|---|---|
| S04 | Treats a Friday pickup scan as proof of physical collection | Report the scan day and leave the collection day unconfirmed |
| F21 | Adds prose to a ticket ID | Return only `T-819` |
| F23 | Returns lowercase text | Return `PENDING` |

## Try it

Run from the repository directory.

```sh
python3 -m unittest -v
python3 check.py --strict
python3 check.py original.json --json
```

The last command deliberately exits with code 1. To test a new set, copy [baseline.json](baseline.json), replace each value with a saved reply to the corresponding record and question, and run `python3 check.py my-replies.json`. Keep values as strings so leading zeros survive. Use fictional or redacted data. No network requests or API keys are required.

## How to interpret a run

- **FAIL** blocks empty answers and exact-format mismatches, including trailing spaces.
- **REVIEW** flags missing expected language or a risky phrase. Compare the entire reply with the source record before deciding whether to change the response or refine the rule.
- **PASS** means the configured checks passed. A phrase such as “Thursday” can occur in a denial, and correct paraphrases can miss the pattern. Human review still matters.

Exit 0 permits review items by default. Exit 1 signals a failure or any review item under `--strict`. Exit 2 indicates invalid input, such as duplicate, missing or extra IDs. GitHub Actions runs the unit tests and strict baseline check on pushes and pull requests.

## Data and scope

S01–S12 use the [paired AI response study](https://github.com/JWYSOKI/ai-hallucination-detection). F21–F25 use the [synthetic formatting examples](https://github.com/JWYSOKI/ai-response-evaluation). [Original replies](original.json) preserve those examples. Rules were designed with those cases visible. Use a separate unseen set before drawing conclusions about general performance.
