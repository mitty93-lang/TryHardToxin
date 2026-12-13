import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / 'tools' / 'audit_privacy_digest.py'


class AuditPrivacyDigestTest(unittest.TestCase):
    def invoke(self, after, findings, bad_digest=None, raw_findings=None):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            contents = {'after.json': json.dumps(after).encode(),
                        'findings.json': raw_findings or json.dumps({"findings": findings, "context": "PRIVATE_ENVELOPE"}).encode()}
            for name, data in contents.items():
                (path / name).write_bytes(data)
            m = {n: hashlib.sha256(b).hexdigest() for n, b in contents.items()}
            if bad_digest:
                m[bad_digest] = '0' * 64
            (path / 'manifest.sha256.json').write_text(json.dumps(m))
            before = {x.name: x.read_bytes() for x in path.iterdir()}
            p = subprocess.run([sys.executable, CLI, path], capture_output=True, text=True)
            self.assertEqual(before, {x.name: x.read_bytes() for x in path.iterdir()})
            return p

    def test_output_counts_only(self):
        after = {'time': 'PRIVATE_TIME', 'properties': {'serial': 'PRIVATE_SERIAL'},
                 'observations': {'PRIVATE_APP': {'status': 'ok', 'output': 'PRIVATE_ENDPT'},
                                  'PRIVATE_2': {'status': 'unavailable', 'error': 'PRIVATE_ERROR'}}}
        fs = [{'id': 'PRIVATE_ID', 'status': 'review', 'detail': 'PRIVATE_DETAIL'},
              {'status': 'configured'}, {'status': 'unknown'}, {'status': 'not_configured'}]
        run = self.invoke(after, fs)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn('PRIVATE', run.stdout + run.stderr)
        self.assertEqual(json.loads(run.stdout)['findings'],
                         {'reported_pass': 1, 'reported_not_configured': 1,
                          'needs_review': 1, 'unverified': 1,
                          'observation_only': 0, 'unrecognized_status': 0})

    def test_untrusted_status_never_echoed(self):
        run = self.invoke({'observations': {'x': {'status': {'BAD': 'TOK'}}}},
                          [{'status': 'BAD_MARKER'}])
        self.assertEqual(run.returncode, 0)
        self.assertNotIn('BAD', run.stdout + run.stderr)
        obj = json.loads(run.stdout)
        self.assertEqual(obj['observations']['unrecognized_status'], 1)
        self.assertEqual(obj['findings']['unrecognized_status'], 1)

    def test_both_digests_required(self):
        for name in ('after.json', 'findings.json'):
            run = self.invoke({'observations': {'x': {}}}, [{}], bad_digest=name)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, '')

    def test_duplicate_and_nonfinite_values_rejected(self):
        for raw in (b'{"findings":[{"status":"review","status":"pass"}]}', b'{"findings":[{"status":NaN}]}'):
            r = self.invoke({'observations': {'x': {}}}, [], raw_findings=raw)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, '')

    def test_no_empty_or_malformed_audits(self):
        for after, findings in (({'observations': {}}, [{}]),
                                ({'observations': {'x': None}}, [{}]),
                                ({'observations': {'x': {}}}, []),
                                ({'observations': {'x': {}}}, [None])):
            self.assertEqual(self.invoke(after, findings).returncode, 2)
