import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "tools/check_preview_download_links.py"
V = 'source-previews/check/v0.1.0'
A = 'source-previews/check/TryHardToxin-check-v0.1.0-source-preview.zip'
REF = V + '/receipt.json'
SHA = '1' * 40
GIT = 'https://github.com/mitty93-lang/TryHardToxin/blob/'
RAW = 'https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/'
HEADER = f'**Latest source preview:** [Check]({V}/README.md)\n'
ROW = f'| [Check]({GIT}{SHA}/{V}/README.md) | [ZIP]({RAW}{SHA}/{A}) · [Evidence]({GIT}{SHA}/{V}/EVIDENCE.md) · [Receipt]({REF}) |\n'


class PreviewLinks(unittest.TestCase):
    def check(self, body):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root/V).mkdir(parents=True)
            (root/REF).write_text(json.dumps({'channel':'source-preview','source_zip':A,'artifact_commit':SHA}))
            (root/'README.md').write_text(body, encoding='utf-8')
            return subprocess.run([sys.executable, '-B', str(CLI), temp], capture_output=True, text=True)

    def test_exact_binding(self):
        r = self.check(HEADER + ROW)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)['matched_rows'], 1)

    def test_mutable_archive_ref(self):
        self.assertEqual(self.check(HEADER + ROW.replace(RAW+SHA, RAW+'main')).returncode, 1)

    def test_wrong_evidence_ref(self):
        self.assertEqual(self.check(HEADER + ROW.replace('/EVIDENCE.md', '/ABOUT.md')).returncode, 1)

    def test_duplicate_rows(self):
        self.assertEqual(self.check(HEADER + ROW + ROW).returncode, 1)

    def test_wrong_latest(self):
        self.assertEqual(self.check(HEADER.replace('/check/', '/other/') + ROW).returncode, 1)

    def test_unlisted_receipt(self):
        self.assertEqual(self.check(HEADER).returncode, 1)
