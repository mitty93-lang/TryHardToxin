import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from verify_host_qualification import STAGES


class CompareHost(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.anchor = "a" * 64

    def archive(self, name, count, manifest=None):
        path = self.root / name
        rows = []
        with zipfile.ZipFile(path, "w") as arc:
            for stage in STAGES[:count]:
                log = stage + ".log"
                data = b"Private benign host log contents"
                arc.writestr(log, data)
                rows.append(dict(stage=stage, log=log, result="pass", exit_code=0,
                                 sha256=hashlib.sha256(data).hexdigest()))
            arc.writestr("qualification.json", json.dumps(dict(
                stages=rows, all_required_pass=count == len(STAGES),
                source_manifest_sha256=manifest or self.anchor)))
        return path, hashlib.sha256(path.read_bytes()).hexdigest()

    def cli(self, a, b):
        return subprocess.run([sys.executable, str(TOOLS / "compare_host_qualification.py"),
                               str(a[0]), str(b[0]), "--before-sha256", a[1],
                               "--after-sha256", b[1], "--manifest-sha256", self.anchor],
                              capture_output=True, text=True)

    def test_retry_recovery_omits_logs(self):
        result = self.cli(self.archive("a.zip", 1), self.archive("b.zip", len(STAGES)))
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("Private", result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual([x["stage"] for x in report["changes"]], list(STAGES[1:]))
        self.assertFalse(report["production_qualified"])

    def test_review_and_wrong_digest_have_different_exits(self):
        a, b = self.archive("a.zip", len(STAGES)), self.archive("b.zip", 0)
        self.assertEqual(self.cli(a, b).returncode, 1)
        self.assertEqual(self.cli((a[0], "0" * 64), b).returncode, 2)

    def test_different_source_anchor_rejected(self):
        self.assertEqual(self.cli(self.archive("a.zip", 1),
                                  self.archive("b.zip", 1, "b" * 64)).returncode, 2)
