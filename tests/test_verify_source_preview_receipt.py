# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from verify_source_preview_receipt import MaterializationError, verify

HEAD = "a"*40


def sha(data):
    return hashlib.sha256(data).hexdigest()


class ReceiptVerifier(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.archive = root / "TryHardToxin-sample-v0.1.0-source-preview.zip"
        self.receipt = root / "receipt.json"
        self.sums = root / "SHA256SUMS"
        manifest = json.dumps({"proof.txt": sha(b"example")}).encode()
        with ZipFile(self.archive, "w") as z:
            z.writestr("proof.txt", b"example")
            z.writestr("SOURCE-SHA256.json", manifest)
        blob = self.archive.read_bytes()
        self.record = {"version": "0.1.0", "channel": "source-preview", "artifact_commit": HEAD,
                       "source_zip": "source-previews/sample/" + self.archive.name, "production_apk": False,
                       "sha256": sha(blob), "bytes": len(blob), "source_files": 1,
                       "packaged_manifest_sha256": sha(manifest)}
        self.sums.write_text(sha(blob) + "  " + self.archive.name + "\n", encoding="ascii")

    def write_receipt(self):
        data = json.dumps(self.record).encode()
        self.receipt.write_bytes(data)
        return sha(data)

    def result(self, commit=HEAD, receipt_hash=None):
        valid_sha = self.write_receipt()
        return verify(self.receipt, receipt_hash or valid_sha, commit, self.sums, self.archive)

    def test_success(self):
        found = self.result()
        self.assertEqual(found["outcome"], "verified")
        self.assertEqual(found["source_files_verified"], 1)
        self.assertFalse(found["production_qualified"])

    def test_wrong_reviewed_receipt(self):
        with self.assertRaises(ValueError):
            self.result(receipt_hash="0"*64)

    def test_wrong_commit(self):
        with self.assertRaises(ValueError):
            self.result(commit="b"*40)

    def test_wrong_channel(self):
        self.record["channel"] = "production"
        with self.assertRaises(ValueError):
            self.result()

    def test_false_production_proof_rejected(self):
        self.record["production_apk"] = 0
        with self.assertRaises(ValueError):
            self.result()

    def test_unexpected_release_version(self):
        self.record["version"] = "2.0.0"
        with self.assertRaises(ValueError):
            self.result()

    def test_wrong_manifest_and_count(self):
        self.record["source_files"] = 2
        with self.assertRaises(ValueError):
            self.result()
        self.record["source_files"] = 1
        self.record["packaged_manifest_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            self.result()

    def test_tampered_archive(self):
        self.archive.write_bytes(b"broken")
        with self.assertRaises(ValueError):
            self.result()

    def test_checksum_bad_and_multiple(self):
        existing = self.sums.read_text()
        for value in ("0"*64 + "  " + self.archive.name, existing * 2):
            self.sums.write_text(value)
            with self.assertRaises(ValueError):
                self.result()

    def test_cli_no_partial_output(self):
        receipt_sha = self.write_receipt()
        self.archive.write_bytes(b"unexpected")
        cmd = [sys.executable, "-B", str(Path(__file__).resolve().parents[1] / "tools/verify_source_preview_receipt.py"),
               "--receipt", str(self.receipt), "--receipt-sha256", receipt_sha, "--expected-commit", HEAD,
               "--checksums", str(self.sums), "--archive", str(self.archive)]
        result = subprocess.run(cmd, capture_output=True, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(str(self.archive).encode(), result.stderr)


class ReceiptMaterialization(unittest.TestCase):
    setUp = ReceiptVerifier.setUp
    write_receipt = ReceiptVerifier.write_receipt
    def test_extract_only_verified_files(self):
        target=self.archive.parent/'verified'
        report=verify(self.receipt,self.write_receipt(),HEAD,self.sums,self.archive,extract_to=target)
        self.assertEqual(report['outcome'],'verified')
        self.assertEqual({p.name for p in target.iterdir()},{'proof.txt','SOURCE-SHA256.json'})
        self.assertEqual((target/'proof.txt').read_bytes(),b'example')

    def test_existing_destination_preserved(self):
        target=self.archive.parent/'occupied'
        target.mkdir()
        marker=target/'keep'
        marker.write_bytes(b'kept')
        with self.assertRaises(MaterializationError):
            verify(self.receipt,self.write_receipt(),HEAD,self.sums,self.archive,extract_to=target)
        self.assertEqual(marker.read_bytes(),b'kept')

    def test_invalid_receipt_never_creates_destination(self):
        target=self.archive.parent/'not-created'
        self.write_receipt()
        with self.assertRaises(ValueError):
            verify(self.receipt,'0'*64,HEAD,self.sums,self.archive,extract_to=target)
        self.assertFalse(target.exists())

    def test_namespace_conflict_rejected_before_destination(self):
        from verify_source_preview_receipt import materialize
        for names in ({'A/a.txt','a/b.txt'},{'a','a/b.txt'}):
            target=self.archive.parent/'ambiguous'
            with self.assertRaises(ValueError):
                materialize(b'',names,target)
            self.assertFalse(target.exists())


class TrustedCheckout(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.rel='source-previews/demo/v0.1.0/receipt.json'
        f=self.root / self.rel
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps({'version':'0.1.0','artifact_commit':HEAD,
                      'source_zip':'source-previews/demo/TryHardToxin-demo-v0.1.0-source-preview.zip'}),encoding='ascii')
        self.hash=sha(f.read_bytes())
        (f.parent.parent/'SHA256SUMS').write_bytes(b'present')
        data=json.dumps({self.rel:self.hash}).encode()
        (self.root/'SOURCE-SHA256.json').write_bytes(data)
        self.manifest=sha(data)

    def test_exact_checkout_identity(self):
        from verify_source_preview_receipt import trusted_inputs
        receipt,digest,head,sums=trusted_inputs(self.root,self.manifest,'demo','0.1.0')
        self.assertEqual(receipt,self.root.resolve()/self.rel)
        self.assertEqual((digest,head,sums.name),(self.hash,HEAD,'SHA256SUMS'))

    def test_manifest_not_trusted(self):
        from verify_source_preview_receipt import trusted_inputs
        with self.assertRaises(ValueError):
            trusted_inputs(self.root,'0'*64,'demo','0.1.0')

    def test_receipt_bytes_changed(self):
        from verify_source_preview_receipt import trusted_inputs
        (self.root/self.rel).write_bytes(b'{}')
        with self.assertRaises(ValueError):
            trusted_inputs(self.root,self.manifest,'demo','0.1.0')

    def test_no_unconfined_slug(self):
        from verify_source_preview_receipt import trusted_inputs
        with self.assertRaises(ValueError):
            trusted_inputs(self.root,self.manifest,'../demo','0.1.0')


class RenamedLocalDownload(unittest.TestCase):
    setUp = ReceiptVerifier.setUp
    write_receipt = ReceiptVerifier.write_receipt

    def test_explicit_opt_in_preserves_identity(self):
        renamed=self.archive.with_name('download (1).zip')
        self.archive.rename(renamed)
        digest=self.write_receipt()
        with self.assertRaises(ValueError):
            verify(self.receipt,digest,HEAD,self.sums,renamed)
        result=verify(self.receipt,digest,HEAD,self.sums,renamed,accept_local_filename=True)
        self.assertEqual(result['archive_sha256'],self.record['sha256'])

    def test_renamed_archive_still_checks_exact_bytes(self):
        renamed=self.archive.with_name('download (1).zip')
        renamed.write_bytes(b'replacement')
        with self.assertRaises(ValueError):
            verify(self.receipt,self.write_receipt(),HEAD,self.sums,renamed,accept_local_filename=True)

    def test_published_checksum_must_keep_canonical_name(self):
        renamed=self.archive.with_name('download (1).zip')
        self.archive.rename(renamed)
        self.sums.write_text(self.record['sha256']+'  '+renamed.name+'\n',encoding='ascii')
        with self.assertRaises(ValueError):
            verify(self.receipt,self.write_receipt(),HEAD,self.sums,renamed,accept_local_filename=True)
