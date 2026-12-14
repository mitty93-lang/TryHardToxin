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
from build_source_preview import archive_bytes


class SourceRebuild(unittest.TestCase):
    def fixture(self, directory, stored=False):
        raw = b"safe sample\n"
        p = Path(directory)
        (p / "guide.md").write_bytes(raw)
        (p / "SOURCE-SHA256.json").write_text(
            json.dumps({"guide.md": hashlib.sha256(raw).hexdigest()}), encoding="utf-8")
        z = p / "archive.zip"
        z.write_bytes(archive_bytes(p, stored=stored)[0])
        return z

    def invoke(self, z, digest=None):
        return subprocess.run([sys.executable, str(TOOLS / "reproduce_source_preview.py"),
                               str(z), "--expect-sha256", digest or hashlib.sha256(z.read_bytes()).hexdigest()],
                              capture_output=True, text=True)

    def test_exact_for_both_methods(self):
        for stored in (False, True):
            with tempfile.TemporaryDirectory() as d:
                z = self.fixture(d, stored)
                r = self.invoke(z)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue(json.loads(r.stdout)["exact_archive_bytes"])

    def test_metadata_drift(self):
        with tempfile.TemporaryDirectory() as d:
            z = self.fixture(d)
            with zipfile.ZipFile(z, "a") as f:
                f.comment = b"different package metadata"
            r = self.invoke(z)
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertEqual(json.loads(r.stdout)["source_files_verified"], 1)

    def test_wrong_trusted_hash_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.invoke(self.fixture(d), "f" * 64).returncode, 2)
