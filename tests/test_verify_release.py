import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.verify_release import signer_fingerprints, verify_apk

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/verify_release.py"
S1 = "a" * 64
S2 = "b" * 64


class VerifyReleaseTests(unittest.TestCase):
    def test_checksum_mode_legacy_entrypoint(self):
        with tempfile.TemporaryDirectory() as work:
            artifact = Path(work) / "artifact"
            artifact.write_bytes(b"trusted bytes")
            hashcode = hashlib.sha256(artifact.read_bytes()).hexdigest()
            args = [sys.executable, str(SCRIPT), str(artifact)]
            good = subprocess.run([*args, hashcode.upper()], capture_output=True, text=True)
            bad = subprocess.run([*args, "0" * 64], capture_output=True, text=True)
            self.assertEqual((good.returncode, good.stdout.strip()), (0, "SHA-256 MATCH"))
            self.assertEqual((bad.returncode, bad.stdout.strip()), (1, "SHA-256 MISMATCH"))

    def test_recognizes_two_signers_and_ignores_public_key_digest(self):
        answer = ("Number of signers: 2\n"
                  f"Signer #2 certificate SHA-256 digest: {S2}\n"
                  f"Signer #1 public key SHA-256 digest: {S2}\n"
                  f"Signer #1 certificate SHA-256 digest: {S1.upper()}\n")
        self.assertEqual(signer_fingerprints(answer), {S1,S2})

    def test_rejects_ambiguous_apksigner_output(self):
        good = f"Signer #1 certificate SHA-256 digest: {S1}\n"
        for text in (good, good+good+"Number of signers: 1\n",
                     good+"Number of signers: 2\n",
                     good+f"Signer #3 certificate SHA-256 digest: {S2}\nNumber of signers: 2\n",
                     good+f"Signer #2 certificate SHA-256 digest: {S1}\nNumber of signers: 2\n"):
            with self.subTest(text=text),self.assertRaises(ValueError):
                signer_fingerprints(text)

    def test_wrong_hash_reports_before_invocation(self):
        with tempfile.TemporaryDirectory() as work:
            artifact = Path(work, "artifact.apk")
            artifact.write_bytes(b"wrong bytes")
            ok, status = verify_apk(artifact,S1,[S2],Path(work,"absent"))
            self.assertFalse(ok)
            self.assertEqual(status,"SHA-256 MISMATCH")

    def test_duplicate_trusted_pin_is_invalid(self):
        with self.assertRaisesRegex(ValueError,"distinct"):
            verify_apk(Path("irrelevant"),S1,[S2,S2.upper()])

    def test_missing_apksigner_is_incomplete(self):
        with tempfile.TemporaryDirectory() as work:
            artifact = Path(work, "artifact.apk")
            artifact.write_bytes(b"trusted bytes")
            h = hashlib.sha256(artifact.read_bytes()).hexdigest()
            ret = subprocess.run([sys.executable,str(SCRIPT),str(artifact),h,
                "--apk-signer-sha256",S1,"--apksigner",str(Path(work,"absent"))],capture_output=True)
            self.assertEqual(ret.returncode,2)
