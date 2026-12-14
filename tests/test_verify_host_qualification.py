# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from verify_host_qualification import STAGES, inspect, verified_bytes

LOG = b"private host-test diagnostic"


def artifact(rows, all_pass, extras=(), tamper=None, *, anchor=None):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as arc:
        report={"stages": rows, "all_required_pass": all_pass}
        if anchor is not None: report["source_manifest_sha256"]=anchor
        arc.writestr("qualification.json", json.dumps(report))
        for row in rows:
            arc.writestr(row["log"], LOG if row["log"] != tamper else LOG + b"x")
        for name, data in extras:
            arc.writestr(name, data)
    return buf.getvalue()


def valid_rows():
    return [{"stage": s, "log": s + ".log", "result": "pass", "exit_code": 0,
             "sha256": hashlib.sha256(LOG).hexdigest()} for s in STAGES]


class HostEvidence(unittest.TestCase):
    def test_complete_and_private(self):
        result = inspect(artifact(valid_rows(), True))
        self.assertEqual(result["verified_logs"], 5)
        self.assertEqual(result["outcome"], "verified_pass")
        self.assertNotIn("private", str(result))
        self.assertFalse(result["production_qualified"])

    def test_early_stop(self):
        result = inspect(artifact(valid_rows()[:2], False))
        self.assertEqual(result["stages"]["catalog"], "unrecorded")
        self.assertFalse(result["complete_record_set"])
        self.assertEqual(result["outcome"], "verified_review")

    def test_defect_recorded(self):
        rows = valid_rows()
        rows[2].update(result="needs_rework", exit_code=5)
        self.assertEqual(inspect(artifact(rows, False))["stages"]["catalog"], "needs_rework")

    def test_runner_timeout(self):
        rows = valid_rows()
        rows[3].update(result="incomplete", exit_code=None, reason="TimeoutExpired")
        self.assertEqual(inspect(artifact(rows, False))["stages"]["requirements-traceability"], "incomplete")

    def test_contradictory(self):
        with self.assertRaises(ValueError):
            inspect(artifact(valid_rows(), False))
        rows = valid_rows()
        rows[0]["exit_code"] = True
        with self.assertRaises(ValueError):
            inspect(artifact(rows, True))

    def test_digest_rejected(self):
        with self.assertRaises(ValueError):
            inspect(artifact(valid_rows(), True, tamper="compile.log"))

    def test_order_and_extra_members_rejected(self):
        with self.assertRaises(ValueError):
            inspect(artifact(list(reversed(valid_rows())), True))
        with self.assertRaises(ValueError):
            inspect(artifact(valid_rows(), True, extras=(("../other.log", b"x"),)))

    def test_duplicate_members_rejected(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            original = artifact(valid_rows(), True, extras=(("compile.log", b"x"),))
        with self.assertRaises(ValueError):
            inspect(original)

    def test_untrusted_bytes(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "a.zip"
            p.write_bytes(artifact(valid_rows(), True))
            with self.assertRaises(ValueError):
                verified_bytes(p, "0"*64)

    def test_cli_exit_codes(self):
        tool = Path(__file__).resolve().parents[1] / "tools" / "verify_host_qualification.py"
        with tempfile.TemporaryDirectory() as root:
            for rows, aggregate, expected in ((valid_rows(), True, 0), (valid_rows()[:2], False, 1),
                                               (valid_rows(), False, 2)):
                p = Path(root) / "a.zip"
                raw = artifact(rows, aggregate)
                p.write_bytes(raw)
                result = subprocess.run([sys.executable, "-B", str(tool), str(p), "--expect-sha256",
                                         hashlib.sha256(raw).hexdigest()], capture_output=True, check=False)
                self.assertEqual(result.returncode, expected)
                self.assertNotIn(LOG, result.stdout)

    def test_expected_source_manifest_matches_exactly(self):
        anchor="1"*64
        self.assertTrue(inspect(artifact(valid_rows(),True,anchor=anchor),anchor)["expected_manifest_matched"])
        self.assertFalse(inspect(artifact(valid_rows(),True,anchor=anchor))["expected_manifest_matched"])
        for raw in (artifact(valid_rows(),True),artifact(valid_rows(),True,anchor="2"*64)):
            with self.assertRaises(ValueError): inspect(raw,anchor)

    def test_invalid_recorded_anchor_is_not_legacy(self):
        with self.assertRaises(ValueError): inspect(artifact(valid_rows(),True,anchor="invalid"))
