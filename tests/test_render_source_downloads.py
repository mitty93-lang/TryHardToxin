import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render_source_downloads import render


class SourceDownloads(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        d=self.root/'source-previews/demo'
        (d/'v0.1.0').mkdir(parents=True)
        basename='TryHardToxin-demo-v0.1.0-source-preview.zip'
        (d/basename).write_bytes(b'fixture')
        self.sums=d/'SHA256SUMS'
        self.sums.write_text('placeholder',encoding='ascii')
        self.receipt=d/'v0.1.0/receipt.json'
        self.row={'version':'0.1.0','channel':'source-preview','artifact_commit':'1'*40,
                  'source_zip':f'source-previews/demo/{basename}','bytes':7,
                  'sha256':hashlib.sha256(b'fixture').hexdigest()}

    def output(self):
        self.receipt.write_text(json.dumps(self.row),encoding='ascii')
        return render(self.root)

    def test_exact_download_links_and_digest(self):
        a=self.output()
        self.assertEqual(a,self.output())
        self.assertIn('/'+'1'*40+'/'+self.row['source_zip'],a)
        self.assertIn('../source-previews/demo/SHA256SUMS',a)
        self.assertIn('../source-previews/demo/v0.1.0/receipt.json',a)
        self.assertIn(self.row['sha256'],a)

    def test_never_render_missing_checksum(self):
        self.sums.unlink()
        with self.assertRaises(ValueError): self.output()

    def test_never_render_unsafe_or_foreign_commit(self):
        self.row['artifact_commit']='main'
        with self.assertRaises(ValueError): self.output()

    def test_reject_archive_outside_its_preview(self):
        self.row['source_zip']=self.row['source_zip'].replace('/demo/','/different/')
        with self.assertRaises(ValueError): self.output()
