from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from compare_source_preview_catalogues import delta


def report(**records):
    return dict(outcome="supported_records_verified", verified=records, legacy_receipts=[])


class CatalogueDelta(unittest.TestCase):
    def test_append_counts(self):
        r = delta(report(old={"sha256": "old"}), report(old={"sha256": "old"}, new={}))
        self.assertEqual(r["added"], ["new"])
        self.assertTrue(r["append_only"])

    def test_changed_and_removed_are_separate(self):
        r = delta(report(a={"sha256": "x"}, b={}), report(a={"sha256": "y"}))
        self.assertEqual(r["changed"], ["a"])
        self.assertEqual(r["removed"], ["b"])
        self.assertFalse(r["append_only"])

    def test_untrusted_cli_exits_without_output(self):
        run = subprocess.run([sys.executable, str(ROOT / "tools/compare_source_preview_catalogues.py"),
                              str(ROOT), str(ROOT), "--before-manifest-sha256", "0"*64,
                              "--after-manifest-sha256", "0"*64], capture_output=True)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, b"")
