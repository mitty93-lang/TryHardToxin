import hashlib
from pathlib import Path
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import warnings
import zipfile

TOOL = Path(__file__).resolve().parent.parent / "tools/verify_jvm_policy_evidence.py"
GOOD = b"PolicyEngine: 13/13 synthetic tests passed\n"


class JvmPolicyEvidenceTest(unittest.TestCase):
    def replay(self, *, output=GOOD, compiler=b"", count=13, wrong_hash=False,
               extra=None, symlink=False):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "jvm.zip"
            with zipfile.ZipFile(p, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                if symlink:
                    info = zipfile.ZipInfo("javac.log")
                    info.create_system = 3
                    info.external_attr = (stat.S_IFLNK | 0o777) << 16
                    archive.writestr(info, compiler)
                else:
                    archive.writestr("javac.log", compiler)
                archive.writestr("jvm.log", output)
                if extra:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", UserWarning)
                        archive.writestr(extra, GOOD)
            checksum = "0" * 64 if wrong_hash else hashlib.sha256(p.read_bytes()).hexdigest()
            return subprocess.run([sys.executable, "-B", str(TOOL), str(p), "--sha256", checksum,
                                   "--expected-tests", str(count)], text=True, capture_output=True)

    def test_success(self):
        result = self.replay()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"tests_passed": 13', result.stdout)

    def test_compiler_output_reported(self):
        self.assertIn('"compiler_output": "recorded"', self.replay(compiler=b"note: details\n").stdout)

    def test_compiler_error_rejected(self):
        self.assertEqual(self.replay(compiler=b"File.java:9: error: compile failure\n").returncode, 2)

    def test_expected_count(self):
        self.assertEqual(self.replay(count=12).returncode, 2)

    def test_zero_count(self):
        self.assertEqual(self.replay(count=0).returncode, 2)

    def test_trailing_text(self):
        self.assertEqual(self.replay(output=GOOD + b"exception\n").returncode, 2)

    def test_wrong_digest(self):
        self.assertEqual(self.replay(wrong_hash=True).returncode, 2)

    def test_duplicate_or_unexpected_entry(self):
        for extra in ("jvm.log", "../jvm.log"):
            with self.subTest(extra=extra):
                self.assertEqual(self.replay(extra=extra).returncode, 2)

    def test_link_entry(self):
        self.assertEqual(self.replay(symlink=True).returncode, 2)

    def test_bounded_log(self):
        self.assertEqual(self.replay(output=b"x" * 131073).returncode, 2)
