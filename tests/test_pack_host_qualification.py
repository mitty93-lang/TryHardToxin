import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from pack_host_qualification import pack
from verify_host_qualification import STAGES


class PackEvidence(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        log=b'benign stage evidence'
        self.anchor='a'*64
        stages=[{'stage':n,'log':n+'.log','result':'pass','exit_code':0,
                 'sha256':hashlib.sha256(log).hexdigest()} for n in STAGES]
        for row in stages:
            (self.root/row['log']).write_bytes(log)
        (self.root/'qualification.json').write_text(json.dumps(
            {'stages':stages,'all_required_pass':True,'source_manifest_sha256':self.anchor}),encoding='ascii')

    def test_reproducible_and_excludes_unrelated_material(self):
        (self.root/'extra.txt').write_bytes(b'unrelated')
        raw,result=pack(self.root,self.anchor)
        self.assertEqual(raw,pack(self.root,self.anchor)[0])
        self.assertTrue(result['expected_manifest_matched'])
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            self.assertEqual(len(archive.namelist()),6)
            self.assertNotIn('extra.txt',archive.namelist())

    def test_modified_log_rejected(self):
        (self.root/'compile.log').write_bytes(b'changed')
        with self.assertRaises(ValueError):pack(self.root,self.anchor)

    def test_wrong_anchor_rejected(self):
        with self.assertRaises(ValueError):pack(self.root,'b'*64)
