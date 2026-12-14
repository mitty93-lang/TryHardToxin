import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI=Path(__file__).resolve().parents[1]/'tools'/'source_integrity.py'


class SourceIntegrityReporting(unittest.TestCase):
    def replay(self, state, bad_manifest=False):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            raw=b'original'
            manifest=json.dumps({'source.txt':hashlib.sha256(raw).hexdigest()}).encode()
            (root/'SOURCE-SHA256.json').write_bytes(manifest)
            if state!='missing':
                (root/'source.txt').write_bytes(raw if state=='correct' else b'changed')
            sha='0'*64 if bad_manifest else hashlib.sha256(manifest).hexdigest()
            return subprocess.run([sys.executable,'-B',str(CLI),'--root',str(root),
                                   '--manifest-sha256',sha,'--json'],capture_output=True,text=True)

    def test_anchored_success(self):
        r=self.replay('correct');self.assertEqual(r.returncode,0,r.stderr)
        d=json.loads(r.stdout);self.assertTrue(d['manifest_anchored']);self.assertEqual(d['verified_files'],1)

    def test_distinguishes_missing_and_changed_content(self):
        for state,kind in [('missing','missing'),('wrong','digest_mismatch')]:
            r=self.replay(state);self.assertEqual(r.returncode,2,r.stderr)
            d=json.loads(r.stdout);self.assertEqual(d['counts'][kind],1)
            self.assertEqual(d['failures'],[{'path':'source.txt','result':kind}])

    def test_false_anchor_never_emits_a_verification_report(self):
        r=self.replay('correct',True);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
