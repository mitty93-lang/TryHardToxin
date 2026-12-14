import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'review_patch_layers.py'
SYS = 'ro.build.version.security_patch'
VEN = 'ro.vendor.build.version.security_patch'
LEG = 'ro.vendor.build.security_patch'
BOOT = 'ro.bootimage.build.version.security_patch'


class PatchLayersTest(unittest.TestCase):
    def run_cli(self, properties, floors, digest=True):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            data = json.dumps({'properties': properties, 'serial': 'PRIVATE-TEST-ID'}).encode()
            (path / 'after.json').write_bytes(data)
            manifest = {'after.json': hashlib.sha256(data).hexdigest() if digest else '0' * 64}
            (path / 'manifest.sha256.json').write_text(json.dumps(manifest))
            return subprocess.run([sys.executable, TOOL, path, '--as-of', '2026-12-13'] +
                                  [arg for floor in floors for arg in ('--floor', floor)],
                                  capture_output=True, text=True)

    def test_equal_and_newer_are_matches(self):
        run = self.run_cli({SYS: '2026-01-01', VEN: '2026-02-01', BOOT: '2026-03-01'},
                           [k+'=2026-01-01' for k in ('system','vendor','boot')])
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)['counts']['matches'], 3)
        self.assertNotIn('PRIVATE-TEST-ID', run.stdout)
        self.assertNotIn('2026-02-01', run.stdout)

    def test_three_layers_remain_independent(self):
        run = self.run_cli({SYS: '2026-11-01', LEG: '2026-02-01', BOOT: ''},
                           [k+'=2026-10-01' for k in ('system','vendor','boot')])
        self.assertEqual(run.returncode, 1)
        self.assertEqual([c['state'] for c in json.loads(run.stdout)['controls']],
                         ['matches','below_floor','unverified'])

    def test_conflicting_aliases_and_future_date(self):
        run = self.run_cli({SYS: '2026-12-14', VEN: '2026-01-01', LEG: '2026-01-02'},
                           [k+'=2026-01-01' for k in ('system','vendor')])
        self.assertEqual(run.returncode, 1)
        self.assertEqual([c['state'] for c in json.loads(run.stdout)['controls']],
                         ['future_dated', 'conflicting'])

    def test_valid_plus_malformed_alias_stays_unverified(self):
        run = self.run_cli({VEN: '2026-01-01', LEG: '2026-02-30'}, ['vendor=2026-01-01'])
        self.assertEqual(run.returncode, 1)
        self.assertEqual(json.loads(run.stdout)['counts']['unverified'], 1)

    def test_legacy_empty_alias_allowed_for_vendor(self):
        run = self.run_cli({VEN: '', LEG: '2026-01-01'}, ['vendor=2026-01-01'])
        self.assertEqual(run.returncode, 0)
        self.assertEqual(len(json.loads(run.stdout)['controls']), 1)

    def test_manifest_mismatch_produces_no_report(self):
        run = self.run_cli({SYS: '2026-01-01'}, ['system=2026-01-01'], digest=False)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, '')

    def test_invalid_policy_and_missing_structure(self):
        for inputs in (['system=2026-12-14'], ['system=2026-02-30'],
                       ['vendor=2026-10-01','vendor=2026-10-01'], ['attestation=2026-01-01']):
            self.assertEqual(self.run_cli({}, inputs).returncode, 2)
        self.assertEqual(self.run_cli([], ['system=2026-01-01']).returncode, 2)


class ZippedPatchLayers(unittest.TestCase):
    def run_archive(self, *, invalid=False, reports=1):
        import zipfile
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'evidence.zip'
            after=json.dumps({'properties':{SYS:'2026-11-01'}, 'serial':'PRIVATE-ID'}).encode()
            members={'before.json':b'{}','after.json':after,'findings.json':b'{}'}
            with zipfile.ZipFile(path,'w') as archive:
                for i in range(reports):
                    prefix=f'audit/replay-{i}/'
                    for name,data in members.items():
                        archive.writestr(prefix+name,data)
                    receipt={name:hashlib.sha256(data).hexdigest() for name,data in members.items()}
                    archive.writestr(prefix+'manifest.sha256.json',json.dumps(receipt))
            sha='0'*64 if invalid else hashlib.sha256(path.read_bytes()).hexdigest()
            return subprocess.run([sys.executable,'-B',str(TOOL),str(path),'--archive-sha256',sha,
                                   '--as-of','2026-12-14','--floor','system=2026-10-01'],
                                  capture_output=True,text=True)

    def test_anchored_single_report(self):
        run=self.run_archive()
        self.assertEqual(run.returncode,0,run.stderr)
        self.assertEqual(json.loads(run.stdout)['counts']['matches'],1)
        self.assertNotIn('PRIVATE-ID',run.stdout)

    def test_wrong_archive_digest(self):
        self.assertEqual(self.run_archive(invalid=True).returncode,2)

    def test_overlapping_audit_selection_rejected(self):
        self.assertEqual(self.run_archive(reports=2).returncode,2)


class BeforeAfterPatchLayers(unittest.TestCase):
    def replay(self, before_present=True, correct_digest=True):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            old=json.dumps({'properties':{SYS:'2026-09-01'},'serial':'PRIVATE'}).encode()
            new=json.dumps({'properties':{SYS:'2026-10-01'},'serial':'PRIVATE'}).encode()
            if before_present:
                (path/'before.json').write_bytes(old)
            (path/'after.json').write_bytes(new)
            manifest={'before.json':hashlib.sha256(old).hexdigest() if correct_digest else '0'*64,
                      'after.json':hashlib.sha256(new).hexdigest()}
            (path/'manifest.sha256.json').write_text(json.dumps(manifest),encoding='ascii')
            return subprocess.run([sys.executable,'-B',str(TOOL),str(path),'--as-of','2026-12-14',
                                   '--floor','system=2026-10-01','--compare-before'],capture_output=True,text=True)

    def test_real_transition_state_not_raw_data(self):
        r=self.replay()
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout)['transitions'],[{'layer':'system','before':'below_floor','after':'matches'}])
        self.assertNotIn('PRIVATE',r.stdout)
        self.assertNotIn('2026-09-01',r.stdout)

    def test_missing_before_rejected(self):
        self.assertEqual(self.replay(before_present=False).returncode,2)

    def test_wrong_before_digest_rejected(self):
        self.assertEqual(self.replay(correct_digest=False).returncode,2)


class PortablePatchPolicy(unittest.TestCase):
    def invoke(self, policy, extra=()):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            after=json.dumps({'properties':{SYS:'2026-11-01'}}).encode()
            (path/'after.json').write_bytes(after)
            (path/'manifest.sha256.json').write_text(json.dumps({'after.json':hashlib.sha256(after).hexdigest()}),encoding='ascii')
            (path/'policy.json').write_bytes(policy)
            run=subprocess.run([sys.executable,'-B',str(TOOL),str(path),'--policy-file',str(path/'policy.json'),*extra],
                               capture_output=True,text=True)
            return run

    def test_exact_policy_digest_preserved(self):
        raw=b'{"schema":1,"as_of":"2026-12-14","floors":{"system":"2026-10-01"}}'
        r=self.invoke(raw)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout)['policy_sha256'],hashlib.sha256(raw).hexdigest())

    def test_no_manual_overrides_for_saved_policy(self):
        raw=b'{"schema":1,"as_of":"2026-12-14","floors":{"system":"2026-10-01"}}'
        self.assertEqual(self.invoke(raw,('--floor','boot=2026-01-01')).returncode,2)

    def test_invalid_duplicate_or_future_floor(self):
        for invalid in (b'{"schema":1,"as_of":"2026-12-14","floors":{"system":"2026-10-01","system":"2026-10-02"}}',
                        b'{"schema":1,"as_of":"2026-12-14","floors":{"boot":"2027-01-01"}}',
                        b' ' * 4097):
            self.assertEqual(self.invoke(invalid).returncode,2)
