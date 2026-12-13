# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from verify_android_instrumentation_coverage import parse_log, policy_counts

SUITE = "com.synthicsoft.tryhardtoxin.SmokeTest"


class InstrumentationCounts(unittest.TestCase):
    def test_actual_compact_shape(self):
        p = parse_log(f"\n{SUITE}:..\n\nTime: 6.939\n\nOK (2 tests)\n")
        self.assertEqual(p["status"], "passed")
        self.assertEqual(p["suites"], {SUITE: 2})

    def test_two_suites(self):
        p = parse_log("pkg.One:.\npkg.Two:..\nTime: 1\nOK (3 tests)")
        self.assertEqual(p["executed"], 3)
        self.assertEqual(p["suites"], {"pkg.One": 1, "pkg.Two": 2})

    def test_failed_without_printing_trace(self):
        p = parse_log("Fatal private line\nFAILURES!!!\nTests run: 2, Failures: 1")
        self.assertEqual(p, {"status": "failed", "executed": 2, "failures": 1, "suites": {}})

    def test_partial_log(self):
        with self.assertRaises(ValueError):
            parse_log(f"{SUITE}:..\nTime: 1")

    def test_skipped_not_passed(self):
        with self.assertRaises(ValueError):
            parse_log(f"{SUITE}:.I\nTime: 1\nOK (1 test)")

    def test_count_mismatch(self):
        with self.assertRaises(ValueError):
            parse_log(f"{SUITE}:.\nTime: 1\nOK (2 tests)")

    def test_repeated_suite(self):
        with self.assertRaises(ValueError):
            parse_log(f"{SUITE}:.\n{SUITE}:.\nTime: 1\nOK (2 tests)")

    def test_zero_count_not_passed(self):
        with self.assertRaises(ValueError):
            parse_log("Time: 1\nOK (0 tests)")

    def test_policy_exact_counts(self):
        self.assertEqual(policy_counts({"schema": 1, "suites": {SUITE: 2}}), {SUITE: 2})
        with self.assertRaises(ValueError):
            policy_counts({"schema": 1, "suites": {SUITE: True}})

    def test_cli_unreadable_missing(self):
        tool = ROOT/"tools/verify_android_instrumentation_coverage.py"
        r = subprocess.run([sys.executable, "-B", str(tool), "--metadata", "never-present.json",
                            "--run-id", "1", "--head-sha", "a"*40, "--policy", "not-there.json",
                            "--bundle", "35", "a.zip", "--bundle", "36", "b.zip",
                            "--bundle", "37.2", "c.zip"], capture_output=True, check=False)
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, b"")
