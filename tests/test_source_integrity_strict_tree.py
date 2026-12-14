import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI=Path(__file__).resolve().parents[1]/'tools'/'source_integrity.py'


class StrictTree(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        (self.root/'sub').mkdir()
        (self.root/'sub'/'example.txt').write_bytes(b'expected')
        raw=json.dumps({'sub/example.txt':hashlib.sha256(b'expected').hexdigest()}).encode()
        (self.root/'SOURCE-SHA256.json').write_bytes(raw)
        self.sha=hashlib.sha256(raw).hexdigest()

    def run_check(self,*flags):
        return subprocess.run([sys.executable,'-B',str(CLI),'--root',str(self.root),
                               '--manifest-sha256',self.sha,'--json',*flags],
                              text=True,capture_output=True)

    def test_clean_strict_tree(self):
        r=self.run_check('--strict-tree');self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout)['undeclared_paths'],[])

    def test_extra_paths_flagged_only_in_strict_mode(self):
        (self.root/'other').mkdir()
        (self.root/'other'/'private').write_bytes(b'ignored extra data')
        (self.root/'sub'/'extra.txt').write_bytes(b'only path is reported')
        r=self.run_check('--strict-tree');self.assertEqual(r.returncode,2,r.stderr)
        self.assertEqual(json.loads(r.stdout)['undeclared_paths'],['other','sub/extra.txt'])
        self.assertEqual(self.run_check().returncode,0)

    def test_linked_directory_not_traversed(self):
        try:
            (self.root/'outside').symlink_to(self.root/'sub',target_is_directory=True)
        except (OSError,NotImplementedError):
            self.skipTest('symlinks unavailable on this host')
        r=self.run_check('--strict-tree')
        self.assertEqual(r.returncode,2,r.stderr)
        self.assertEqual(json.loads(r.stdout)['undeclared_paths'],['outside'])
