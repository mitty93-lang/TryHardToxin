import hashlib
import json
import pathlib
import stat
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile

TOOL = pathlib.Path(__file__).resolve().parents[1] / 'tools' / 'verify_evidence_bundle.py'
DIR = 'audit/20261213T120000Z/'
FILES = {'before.json': b'{}', 'after.json': b'{"private":"fixture-id"}', 'findings.json': b'[]'}


class EvidenceBundleTest(unittest.TestCase):
    def probe(self, edit=None, bad_anchor=False):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            path = root / 'test.zip'
            manifest = {name: hashlib.sha256(blob).hexdigest() for name, blob in FILES.items()}
            rows = [(DIR + name, data) for name, data in FILES.items()]
            rows.extend([(DIR + 'manifest.sha256.json', json.dumps(manifest).encode()),
                         ('result.json', b'{}')])
            if edit:
                edit(rows, manifest)
            with warnings.catch_warnings(), zipfile.ZipFile(path, 'w') as z:
                warnings.simplefilter('ignore', UserWarning)
                for name, data in rows:
                    z.writestr(name, data)
            expected = '0'*64 if bad_anchor else hashlib.sha256(path.read_bytes()).hexdigest()
            proc = subprocess.run([sys.executable, TOOL, path, '--sha256', expected],
                                  capture_output=True, text=True)
            self.assertEqual(list(root.iterdir()), [path])
            return proc

    def test_verified_and_private(self):
        p = self.probe()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)['audit_files_verified'], 3)
        self.assertEqual(json.loads(p.stdout)['top_level_files_checked'], 1)
        self.assertNotIn('fixture-id', p.stdout)

    def test_wrong_outer_digest(self):
        self.assertIn('trusted digest', self.probe(bad_anchor=True).stderr)

    def test_mutated_inner_member(self):
        p = self.probe(lambda rows, _: rows.__setitem__(1, (DIR+'after.json', b'[]')))
        self.assertEqual(p.returncode, 2)
        self.assertIn('member SHA-256 mismatch', p.stderr)

    def test_incomplete_manifest(self):
        p = self.probe(lambda rows, _: rows.append((DIR+'other.json', b'[]')))
        self.assertEqual(p.returncode, 2)
        self.assertIn('cover exactly', p.stderr)

    def test_hidden_and_ambiguous_member_names(self):
        for name in ('../escape', 'RESULT.json', 'result.json', 'audit/loose.json', '/absolute'):
            p = self.probe(lambda rows, _: rows.append((name, b'x')))
            self.assertEqual(p.returncode, 2)
            self.assertNotIn(name, p.stderr)

    def test_symlink(self):
        def edit(rows, _):
            info = zipfile.ZipInfo('link')
            info.create_system = 3
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            rows.append((info, b'target'))
        self.assertEqual(self.probe(edit).returncode, 2)

    def test_duplicate_json_keys(self):
        def edit(rows, _):
            rows[3] = (DIR+'manifest.sha256.json', b'{"after.json":"a","after.json":"b"}')
        p = self.probe(edit)
        self.assertEqual(p.returncode, 2)
        self.assertIn('unambiguous JSON', p.stderr)

    def test_member_count_limit(self):
        self.assertEqual(self.probe(lambda rows, _: rows.extend(
            (f'extra_{i}.log', b'') for i in range(257))).returncode, 2)
