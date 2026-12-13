import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / 'tools' / 'compare_audit_controls.py'
KEYS = ('package_verifier_enable', 'verifier_verify_adb_installs',
        'ota_disable_automatic_update', 'adb_wifi_enabled')


def snapshot(values):
    return {'device': 'PRIVATE_ID', 'settings': dict(zip(('global:'+k for k in KEYS), values))}


class AuditDeltaTest(unittest.TestCase):
    def invoke(self, left, right, flags=(), bad=None):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            data = {}
            for name, obj in (('before.json', left), ('after.json', right)):
                b = json.dumps(obj).encode()
                (folder / name).write_bytes(b)
                data[name] = hashlib.sha256(b).hexdigest() if bad != name else '0'*64
            (folder / 'manifest.sha256.json').write_text(json.dumps(data))
            return subprocess.run([sys.executable, CLI, folder, *flags], capture_output=True, text=True)

    def test_exact_transition_and_no_private_strings(self):
        r = self.invoke(snapshot(('0','1','1','0')), snapshot(('1','0','1','0')))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertNotIn('PRIVATE_ID', r.stdout+r.stderr)
        self.assertEqual(json.loads(r.stdout)['counts'],
                         {'improved': 1, 'regressed': 1, 'unchanged_match': 1,
                          'unchanged_mismatch': 1, 'not_comparable': 0})

    def test_two_unknowns_not_equal_proof(self):
        r = self.invoke(snapshot(('null','1','0','0')), snapshot(('null','1','0','0')))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)['counts']['not_comparable'], 1)

    def test_improvement_only_returns_zero(self):
        r = self.invoke(snapshot(('0','1','0','1')), snapshot(('1','1','0','0')))
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)['counts']['improved'], 2)

    def test_both_hashes_required(self):
        for name in ('before.json','after.json'):
            a = snapshot(('1','1','0','0'))
            r = self.invoke(a, a, bad=name)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, '')

    def test_patch_rule_is_same_in_both_snapshots(self):
        a, b = [snapshot(('1','1','0','0')) for _ in range(2)]
        a['properties'] = {'ro.build.version.security_patch':'2026-10-01'}
        b['properties'] = {'ro.build.version.security_patch':'2026-11-01'}
        r = self.invoke(a,b,flags=('--min-framework-patch','2026-11-01'))
        self.assertEqual(r.returncode, 0)
        row = json.loads(r.stdout)['controls'][-1]
        self.assertEqual((row['control'],row['transition']),('framework_patch_floor','improved'))

    def test_missing_settings_rejected(self):
        r = self.invoke({}, snapshot(('1','1','0','0')))
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, '')
