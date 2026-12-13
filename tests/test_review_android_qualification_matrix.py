import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

CLI = Path(__file__).resolve().parents[1] / 'tools' / 'review_android_qualification_matrix.py'
APIS = ('35','36','37.2')
CHECKS = ('boot','install','instrumentation','audit','postcondition_report',
          'installer_report','network_policy_report','webview_provider_report')


class QualificationMatrixTest(unittest.TestCase):
    def invoke(self, changed=None, drop=False, bad_anchor=False, swap=False):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cmd = [sys.executable, '-B', CLI]
            for api in APIS[:-1] if drop else APIS:
                report = {'requested_api': api, 'reported_sdk': api.split('.')[0],
                          'reported_full_sdk': api if '.' in api else '',
                          'reported_minor_sdk': '', 'result': 'pass',
                          'image': 'system-images;android-'+api+';google_apis;x86_64',
                          'apk_sha256': 'a'*64, 'test_apk_sha256': 'b'*64,
                          'checks': {k:'pass' for k in CHECKS},
                          'build_fingerprint':'PRIVATE_FINGERPRINT'}
                if changed and api == '37.2':
                    changed(report)
                path = root/(api+'.zip')
                content = {'before.json':b'{}','after.json':b'{}','findings.json':b'{}'}
                with zipfile.ZipFile(path,'w') as z:
                    for n,v in content.items():
                        z.writestr('audit/test/'+n,v)
                    z.writestr('audit/test/manifest.sha256.json',json.dumps({
                        n:hashlib.sha256(v).hexdigest() for n,v in content.items()}))
                    z.writestr('result.json',json.dumps(report))
                expected = '0'*64 if bad_anchor and api == '37.2' else hashlib.sha256(path.read_bytes()).hexdigest()
                cmd.extend(['--bundle','36' if swap and api=='37.2' else api,expected,str(path)])
            return subprocess.run(cmd, capture_output=True, text=True)

    def test_complete_exact_matrix(self):
        p = self.invoke()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertNotIn('PRIVATE_FINGERPRINT',p.stdout+p.stderr)
        result = json.loads(p.stdout)
        self.assertEqual(result['verified_archives'],3)
        self.assertTrue(result['shared_app_and_test_apk_digests'])

    def test_wrong_minor_api_cannot_substitute(self):
        p = self.invoke(lambda r:r.update(reported_full_sdk='37.0'))
        self.assertEqual(p.returncode,1)
        self.assertEqual(json.loads(p.stdout)['api_checks']['37.2'],'review')

    def test_missing_required_ci_step(self):
        p = self.invoke(lambda r:r['checks'].pop('instrumentation'))
        self.assertEqual(p.returncode,1)
        self.assertFalse(json.loads(p.stdout)['all_api_results_match'])

    def test_distinct_binaries_do_not_combine(self):
        p = self.invoke(lambda r:r.update(test_apk_sha256='d'*64))
        self.assertEqual(p.returncode,1)
        data = json.loads(p.stdout)
        self.assertTrue(data['all_api_results_match'])
        self.assertFalse(data['shared_app_and_test_apk_digests'])

    def test_wrong_hash_rejected(self):
        p = self.invoke(bad_anchor=True)
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,'')

    def test_missing_and_duplicate_api_rejected(self):
        for kw in ({'drop':True},{'swap':True}):
            self.assertEqual(self.invoke(**kw).returncode,2)
