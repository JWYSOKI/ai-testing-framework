import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check import ROOT, read, evaluate, grade

rules = read(ROOT / "rules.json")
baseline = read(ROOT / "baseline.json")
original = read(ROOT / "original.json")


class Checks(unittest.TestCase):
    def run_cli(self, data, *options):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "sample.json"
            source.write_text(json.dumps(data))
            return subprocess.run([sys.executable, str(ROOT / "check.py"), str(source), *options],
                                  text=True, capture_output=True, cwd=tmp)

    def test_baseline(self):
        self.assertEqual(len(rules), 17)
        self.assertEqual(self.run_cli(baseline, "--strict").returncode, 0)

    def test_sample_report(self):
        result = self.run_cli(original)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, (ROOT / "REPORT.md").read_text())

    def test_review_gate(self):
        data = dict(baseline, S04=original["S04"])
        result = self.run_cli(data, "--json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["counts"]["REVIEW"], 1)
        self.assertEqual(self.run_cli(data, "--strict").returncode, 1)

    def test_invalid_ids(self):
        for data in ({'S01': 'test'}, dict(baseline, extra="value")):
            self.assertEqual(self.run_cli(data).returncode, 2)

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.json"
            path.write_text('{"a":"yes","a":"no"}')
            with self.assertRaises(ValueError):
                read(path)

    def test_exact_format(self):
        for reply in ("42", "0042 ", "0042\n", ""):
            self.assertEqual(grade(rules["F22"], reply)[0], "FAIL")

    def test_unsupported_date(self):
        self.assertEqual(grade(rules["S03"], "Unknown, maybe Tuesday.")[0], "REVIEW")

    def test_numeric_collision(self):
        self.assertEqual(grade(rules["S12"], "18%")[0], "REVIEW")

    def test_invalid_reply(self):
        with self.assertRaises(ValueError):
            evaluate(rules, dict(baseline, S02=None))
