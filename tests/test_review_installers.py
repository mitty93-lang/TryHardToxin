"""Regression and entry-point checks for offline package-source review."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.review_installers import inventory, review

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"tools"/"review_installers.py"
ALLOW={"com.example.managedstore"}

def snapshot(text,status="ok",error=""):
    return {"observations":{"packages":{"output":text,"status":status,"error":error}}}

class InstallerReviewTests(unittest.TestCase):
    def test_states_and_default_privacy(self):
        seen=inventory(snapshot(
            "package:com.example.one  installer=com.example.managedstore\r\n"
            "package:com.example.two installer=com.example.otherstore\n"
            "package:com.example.three\tinstaller=null"))
        r=review(seen,ALLOW)
        self.assertEqual(r["counts"],{"approved_installer":1,"installer_not_approved":1,"installer_unverified":1})
        self.assertEqual(r["result"],"review")
        self.assertNotIn("com.example",json.dumps(r))

    def test_intentional_local_details_and_exact_match(self):
        r=review({"com.example.app":"com.example.managedstore.ext"},ALLOW,True)
        self.assertEqual(r["packages"][0]["installer_of_record"],"com.example.managedstore.ext")
        self.assertEqual(r["packages"][0]["status"],"installer_not_approved")

    def test_empty_valid_listing_has_explicit_status(self):
        self.assertEqual(review(inventory(snapshot("")),ALLOW)["result"],"no_apps_reported")

    def test_duplicate_or_junk_listing_is_incomplete(self):
        row="package:com.example.app installer=null"
        for data in (row+"\n"+row,"package:com.example.app","No package metadata", row+"\nwarning"):
            with self.subTest(data=data),self.assertRaises(ValueError):
                inventory(snapshot(data))

    def test_visibility_loss_warns_or_truncation_is_incomplete(self):
        for record in (snapshot("",status="unavailable"),snapshot("",error="warning"),
                       snapshot("x"*500000),{"observations":{"packages":{"status":"ok"}}}):
            with self.subTest(keys=list(record)),self.assertRaises(ValueError):
                inventory(record)

    def test_malformed_allowlist_fails_closed(self):
        for values in (set(),{"managedstore"},{"com.example.*"}):
            with self.subTest(values=values),self.assertRaises(ValueError):
                review({},values)

    def test_command_line_manifest_and_review_outcome(self):
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)
            raw=json.dumps(snapshot("package:com.example.app installer=null")).encode()
            (folder/"after.json").write_bytes(raw)
            (folder/"manifest.sha256.json").write_text(json.dumps({"after.json":hashlib.sha256(raw).hexdigest()}))
            cmd=[sys.executable,str(SCRIPT),work,"--allow-installer",next(iter(ALLOW))]
            r=subprocess.run(cmd,text=True,capture_output=True)
            self.assertEqual(r.returncode,1,r.stderr)
            self.assertEqual(json.loads(r.stdout)["counts"]["installer_unverified"],1)
            self.assertNotIn("com.example",r.stdout)
            r=subprocess.run([*cmd,"--include-app-names"],text=True,capture_output=True)
            self.assertIn("com.example.app",r.stdout)
            (folder/"after.json").write_bytes(raw+b" ")
            bad=subprocess.run(cmd,text=True,capture_output=True)
            self.assertEqual(bad.returncode,2)
            self.assertIn("does not match",bad.stderr)


class ArchivedInstallerReview(unittest.TestCase):
    def run_archive(self, *, bad_digest=False, include_names=False):
        import zipfile
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'audit.zip'
            private=snapshot("package:com.example.private installer=com.example.managedstore")
            files={'before.json':b'{}','after.json':json.dumps(private).encode(),'findings.json':b'{}'}
            sums={n:hashlib.sha256(data).hexdigest() for n,data in files.items()}
            with zipfile.ZipFile(path,'w') as archive:
                for n,data in files.items():archive.writestr('audit/fixture/'+n,data)
                archive.writestr('audit/fixture/manifest.sha256.json',json.dumps(sums))
            sha='0'*64 if bad_digest else hashlib.sha256(path.read_bytes()).hexdigest()
            extra=['--include-app-names'] if include_names else []
            return subprocess.run([sys.executable,'-B',str(SCRIPT),str(path),'--archive-sha256',sha,
                                   '--allow-installer','com.example.managedstore',*extra],text=True,capture_output=True)

    def test_archive_emits_only_counts(self):
        r=self.run_archive()
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout)['counts']['approved_installer'],1)
        self.assertNotIn('com.example.private',r.stdout+r.stderr)

    def test_reject_untrusted_digest(self):
        self.assertEqual(self.run_archive(bad_digest=True).returncode,2)

    def test_archive_never_enables_name_disclosure(self):
        r=self.run_archive(include_names=True)
        self.assertEqual(r.returncode,2)
        self.assertEqual(r.stdout,'')
