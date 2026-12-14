from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from export_source_preview_checksums import lines


class ChecksumExport(unittest.TestCase):
    def test_sorted_sha256sum_output(self):
        report = {"outcome": "supported_records_verified", "verified": {
            "z": {"archive": "z.zip", "sha256": "b"*64},
            "a": {"archive": "a.zip", "sha256": "a"*64}}}
        self.assertEqual(lines(report), "a"*64+"  a.zip\n"+"b"*64+"  z.zip\n")

    def test_reject_partial_registry(self):
        for state in ("review", "supported_records_verified"):
            with self.assertRaises(ValueError):
                lines({"outcome": state, "verified": {}})

    def test_invalid_anchor_emits_no_checksums(self):
        proc = subprocess.run([sys.executable, str(ROOT / "tools/export_source_preview_checksums.py"),
                               str(ROOT), "--expect-manifest-sha256", "f"*64], capture_output=True)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, b"")
