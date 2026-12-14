# SPDX-License-Identifier: MIT
import hashlib,json
from pathlib import Path
import sys,tempfile,unittest,zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from verify_source_preview_registry import inspect
def sha(data): return hashlib.sha256(data).hexdigest()
class Registry(unittest.TestCase):
    def setUp(self):
        work=tempfile.TemporaryDirectory(); self.addCleanup(work.cleanup)
        self.root=Path(work.name);self.proj=self.root/"source-previews/example"
        self.rec=self.proj/"v0.1.0/receipt.json";self.rec.parent.mkdir(parents=True)
        self.arc=self.proj/"TryHardToxin-example-v0.1.0-source-preview.zip"
        raw=b"plain source"
        digest=json.dumps({"README.md":sha(raw)}).encode()
        with zipfile.ZipFile(self.arc,"w") as z:
            z.writestr("README.md",raw);z.writestr("SOURCE-SHA256.json",digest)
        f=self.arc.read_bytes();self.sums=self.proj/"SHA256SUMS"
        self.sums.write_text(f"{sha(f)}  {self.arc.name}\n")
        self.record={"channel":"source-preview","production_apk":False,"artifact_commit":"a"*40,
                     "version":"0.1.0","sha256":sha(f),"bytes":len(f),"source_files":1,
                     "packaged_manifest_sha256":sha(digest),"source_zip":self.arc.relative_to(self.root).as_posix()}
        self.rec.write_text(json.dumps(self.record));self.trusted=self.anchor({self.rec.relative_to(self.root).as_posix():sha(self.rec.read_bytes())})
    def anchor(self,rows):
        p=self.root/"SOURCE-SHA256.json";p.write_text(json.dumps(rows));return sha(p.read_bytes())
    def run_it(self):return inspect(self.root,self.trusted)
    def test_supported_registry(self):
        r=self.run_it();self.assertEqual(r["verified_modern_receipts"],1);self.assertFalse(r["production_qualified"])
    def test_untrusted_manifest(self):
        with self.assertRaises(ValueError): inspect(self.root,"0"*64)
    def test_missing_checksum_sidecar(self):
        self.sums.unlink();self.assertEqual(self.run_it()["outcome"],"review")
    def test_changed_archive(self):
        self.arc.write_bytes(b"different");self.assertEqual(len(self.run_it()["issues"]["invalid_or_mismatched_packages"]),1)
    def test_untracked_receipt(self):
        p=self.proj/"v0.2.0/receipt.json";p.parent.mkdir();p.write_text("{}")
        self.assertEqual(len(self.run_it()["issues"]["untracked_receipts"]),1)
    def test_changed_anchored_receipt(self):
        self.rec.write_text("{}");self.assertEqual(len(self.run_it()["issues"]["invalid_receipts"]),1)
    def test_missing_tracked_receipt(self):
        self.rec.unlink();self.assertEqual(len(self.run_it()["issues"]["missing_tracked_receipts"]),1)
    def test_unbound_archive_in_modern_project(self):
        (self.proj/"extra.zip").write_bytes(b"unexpected");self.assertEqual(len(self.run_it()["issues"]["unbound_archives_in_modern_projects"]),1)
    def test_older_unbound_archive_on_own(self):
        p=self.root/"source-previews/legacy";p.mkdir();(p/"archive.zip").write_bytes(b"legacy")
        self.assertEqual(self.run_it()["archives_without_modern_binding"],["source-previews/legacy/archive.zip"])
    def test_cross_project_pointer(self):
        self.record["source_zip"]=self.record["source_zip"].replace("/example/","/other/")
        self.rec.write_text(json.dumps(self.record));self.trusted=self.anchor({self.rec.relative_to(self.root).as_posix():sha(self.rec.read_bytes())})
        self.assertEqual(self.run_it()["verified_modern_receipts"],0)
