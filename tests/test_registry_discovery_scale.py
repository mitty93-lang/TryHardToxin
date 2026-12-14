from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from verify_source_preview_registry import MAX_PROJECTS, discovered


def add(root,i,version=True):
    base=root/'source-previews'/f'sample-{i:03d}'
    base.mkdir(parents=True)
    if version:
        v=base/'v0.1.0'
        v.mkdir()
        (v/'receipt.json').touch()
        (base/'example.zip').touch()


class RegistryDiscoveryScale(unittest.TestCase):
    def test_substantial_release_history(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for i in range(90): add(root,i)
            receipts,zips=discovered(root)
            self.assertEqual((len(receipts),len(zips)),(90,90))
            self.assertIn('source-previews/sample-089/v0.1.0/receipt.json',receipts)

    def test_still_bounds_project_count(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for i in range(MAX_PROJECTS+1): add(root,i,False)
            with self.assertRaises(ValueError): discovered(root)
