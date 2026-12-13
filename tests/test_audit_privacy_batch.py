# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from audit_privacy_batch import batch


def fixture(path, reports, damage=False):
    with ZipFile(path, "w") as z:
        for i, (observations, findings) in enumerate(reports):
            files = {
                "before.json": b"{}",
                "after.json": json.dumps({"device": "private-fingerprint",
                    "observations": {f"private-observation-{j}": {"status": status, "value": "private-value"}
                                     for j, status in enumerate(observations)}}).encode(),
                "findings.json": json.dumps({"findings": [{"status": s, "package": "private-package"}
                                                         for s in findings]}).encode(),
            }
            manifest = {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}
            for name, data in files.items():
                z.writestr(f"audit/report-{i}/{name}", data + b" " if damage and name == "after.json" else data)
            z.writestr(f"audit/report-{i}/manifest.sha256.json", json.dumps(manifest))
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


class BatchPrivacy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.one = fixture(self.root / "private-local-name.zip", [(["ok", "unavailable"], ["pass", "review"])])
        self.two = fixture(self.root / "second.zip", [(["ok"], ["reported"]), (["other"], ["unknown"])])

    def test_multi_archive_multiple_audits(self):
        result = batch([self.one, self.two])
        self.assertEqual(result["archives"], 2)
        self.assertEqual(result["completed_audits"], 3)
        self.assertEqual(result["totals"], {"observations": 4, "findings": 4})

    def test_known_value_mapping(self):
        result = batch([self.one, self.two])
        self.assertEqual(result["observations"], {"available": 2, "unavailable": 1, "unrecognized_status": 1})
        self.assertEqual(result["findings"]["reported_pass"], 1)
        self.assertEqual(result["findings"]["unverified"], 1)

    def test_order_invariant(self):
        self.assertEqual(batch([self.one, self.two]), batch([self.two, self.one]))

    def test_no_value_path_or_hash_disclosure(self):
        data = json.dumps(batch([self.one, self.two]))
        self.assertNotIn("private", data)
        self.assertNotIn(self.one[1], data)
        self.assertNotIn("report-0", data)

    def test_bad_outer_digest(self):
        with self.assertRaises(ValueError):
            batch([(self.one[0], "a"*64)])

    def test_bad_inner_digest(self):
        bad = fixture(self.root / "damaged.zip", [(["ok"], ["pass"])], damage=True)
        with self.assertRaises(ValueError):
            batch([bad])

    def test_no_duplicate_archive(self):
        with self.assertRaises(ValueError):
            batch([self.one, self.one])

    def test_empty_batch_rejected(self):
        with self.assertRaises(ValueError):
            batch([])

    def test_malformed_audit_rejected(self):
        bad = fixture(self.root / "invalid.zip", [([], ["pass"])])
        with self.assertRaises(ValueError):
            batch([self.one, bad])

    def test_cli_fail_closed_and_private(self):
        path, sha = self.one
        tool = Path(__file__).resolve().parents[1] / "tools" / "audit_privacy_batch.py"
        out = subprocess.run([sys.executable, "-B", str(tool), "--archive", str(path), sha,
                              "--archive", str(path), "a"*64], capture_output=True, check=False)
        self.assertEqual(out.returncode, 2)
        self.assertEqual(out.stdout, b"")
        self.assertNotIn(b"private", out.stderr)
