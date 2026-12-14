import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

CLI = Path(__file__).resolve().parents[1] / 'tools' / 'build_source_preview.py'


class SourcePreviewPackagerTest(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.parent = Path(area.name)
        self.src = self.parent / 'source'
        self.src.mkdir()
        self.manifest = self.src / 'SOURCE-SHA256.json'
        (self.src / 'a.txt').write_bytes(b'example')
        self.sha = hashlib.sha256(b'example').hexdigest()

    def make(self, name, rows=None, raw=None, flags=()):
        self.manifest.write_bytes(raw or json.dumps(rows if rows is not None else
                                                   {'a.txt': self.sha}).encode())
        output = self.parent / name
        p = subprocess.run([sys.executable, CLI, self.src, output, *flags],
                           capture_output=True, text=True)
        return p, output

    def test_exact_determinism_and_allowlist(self):
        (self.src / 'private.local').write_bytes(b'DO NOT SHIP')
        a, p = self.make('first.zip')
        b, q = self.make('second.zip')
        self.assertEqual((a.returncode, b.returncode), (0, 0), a.stderr+b.stderr)
        self.assertEqual(p.read_bytes(), q.read_bytes())
        self.assertEqual(json.loads(a.stdout)['sha256'], hashlib.sha256(p.read_bytes()).hexdigest())
        with zipfile.ZipFile(p) as z:
            self.assertEqual(z.namelist(), ['SOURCE-SHA256.json','a.txt'])
            self.assertEqual(z.getinfo('a.txt').date_time, (1980,1,1,0,0,0))

    def test_existing_destination_never_replaced(self):
        p = self.parent / 'existing.zip'
        p.write_bytes(b'preserved')
        result, _ = self.make(p.name)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(p.read_bytes(), b'preserved')

    def test_digest_mismatch_has_no_destination(self):
        r, p = self.make('invalid.zip', {'a.txt': '0' * 64})
        self.assertEqual(r.returncode, 2)
        self.assertFalse(p.exists())

    def test_unknown_unsafe_and_case_equivalent_paths(self):
        for row in ({'../a.txt': self.sha}, {'A.txt': self.sha,'a.txt': self.sha},
                    {'CON.txt': self.sha}, {'SOURCE-SHA256.json': self.sha},
                    {'a\\b': self.sha}, {'missing.txt': self.sha}):
            r, p = self.make('invalid.zip', row)
            self.assertEqual(r.returncode, 2, row)
            self.assertFalse(p.exists())

    def test_duplicate_manifest_entries(self):
        r, p = self.make('invalid.zip', raw=b'{"a.txt":"first","a.txt":"second"}')
        self.assertEqual(r.returncode, 2)
        self.assertFalse(p.exists())

    def test_symlinked_file_is_not_packaged(self):
        path = self.src / 'link.txt'
        try:
            path.symlink_to(self.src / 'a.txt')
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation unavailable")
        r, p = self.make('invalid.zip', {'link.txt': self.sha})
        self.assertEqual(r.returncode, 2)
        self.assertFalse(p.exists())

    def test_stored_reproducibility_and_metadata(self):
        a, first = self.make('stored-first.zip', flags=('--stored',))
        b, second = self.make('stored-second.zip', flags=('--stored',))
        self.assertEqual((a.returncode, b.returncode), (0, 0), a.stderr+b.stderr)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        report = json.loads(a.stdout)
        self.assertEqual(report['compression'], 'stored')
        self.assertIsNone(report['compression_runtime'])
        with zipfile.ZipFile(first) as archive:
            for entry in archive.infolist():
                self.assertEqual(entry.compress_type, zipfile.ZIP_STORED)
                self.assertEqual(entry.file_size, entry.compress_size)

    def test_stored_never_overwrites_or_skips_digest(self):
        existing = self.parent / 'existing.zip'
        existing.write_bytes(b'preserved')
        a, _ = self.make(existing.name, flags=('--stored',))
        b, absent = self.make('invalid.zip', {'a.txt': '0'*64}, flags=('--stored',))
        self.assertEqual((a.returncode, b.returncode), (2, 2))
        self.assertEqual(existing.read_bytes(), b'preserved')
        self.assertFalse(absent.exists())
