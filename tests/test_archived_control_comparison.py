import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

CLI=Path(__file__).resolve().parents[1]/'tools'/'compare_audit_controls.py'


class ArchiveComparison(unittest.TestCase):
    def run_sample(self, flavor):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'sample.zip'
            raw=json.dumps({'settings':{},'properties':{},'serial':'PRIVATE'}).encode()
            files={'before.json':raw,'after.json':raw,'findings.json':b'{}'}
            hashes={n:hashlib.sha256(data).hexdigest() for n,data in files.items()}
            if flavor=='inner': hashes['before.json']='0'*64
            with zipfile.ZipFile(p,'w') as z:
                for name,data in files.items():z.writestr('audit/evidence/'+name,data)
                z.writestr('audit/evidence/manifest.sha256.json',json.dumps(hashes))
            sha='0'*64 if flavor=='outer' else hashlib.sha256(p.read_bytes()).hexdigest()
            flags=['--counts-only'] if flavor=='private' else []
            return subprocess.run([sys.executable,'-B',str(CLI),str(p),'--archive-sha256',sha,*flags],text=True,capture_output=True)

    def test_compare_counts_without_private_fields(self):
        private,full=self.run_sample('private'),self.run_sample('full')
        self.assertEqual((private.returncode,full.returncode),(1,1),private.stderr+full.stderr)
        self.assertEqual(json.loads(private.stdout)['counts'],json.loads(full.stdout)['counts'])
        self.assertNotIn('controls',json.loads(private.stdout))
        self.assertNotIn('PRIVATE',private.stdout+full.stdout)

    def test_archive_digest_mismatch(self):
        self.assertEqual(self.run_sample('outer').returncode,2)

    def test_snapshot_manifest_mismatch(self):
        self.assertEqual(self.run_sample('inner').returncode,2)
