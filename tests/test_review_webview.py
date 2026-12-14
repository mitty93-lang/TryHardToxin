"""Defensive WebView provider-policy regression tests."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.review_webview import expected_policy,review

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"tools"/"review_webview.py"
APP="com.example.webview"
STATE="""Current WebView Update Service state
  Current WebView package (name, version): (com.example.webview, 100.2.3)
  Number of relros started: 1
  Number of relros finished: 1
  WebView package dirty: false
  Any WebView package installed: true
  Preferred WebView package (name, version): (com.example.other, 100.2.3)
  WebView packages:
    Valid package com.example.webview (versionName: 100.2.3, versionCode: 5673, targetSdkVersion: 34) is  installed/enabled for all users
"""
INV="package:android versionCode:37  installer=null\npackage:com.example.webview versionCode:5673  installer=null"
POL={APP:5673}

def observed(output,status="ok",error=""):
    return {"status":status,"output":output,"error":error}

def snap(state=STATE,inv=INV):
    return {"observations":{"webview":observed(state),"all_packages":observed(inv)}}

class WebViewTests(unittest.TestCase):
    def test_corroborated_active_not_preferred(self):
        r=review(snap(),POL)
        self.assertEqual(r["counts"],dict(matches=3,not_matching=0,unverified=0,conflicting=0))
        self.assertNotIn(APP,json.dumps(r))

    def test_floor_is_per_package(self):
        self.assertEqual(review(snap(),{APP:5674})["controls"][1]["status"],"not_matching")
        r=review(snap(),{"com.example.other":1})
        self.assertEqual(r["controls"][0]["status"],"not_matching")
        self.assertEqual(r["controls"][1]["status"],"unverified")

    def test_version_sources_disagreement_and_duplicate(self):
        for inv in (INV.replace("5673","5674"), INV+"\npackage:com.example.webview versionCode:5673 installer=null"):
            with self.subTest(inv=inv):
                self.assertEqual(review(snap(inv=inv),POL)["controls"][1]["status"],"conflicting")

    def test_unreported_and_unavailable_package(self):
        r=review(snap(inv="package:android versionCode:37"),POL)
        self.assertEqual(r["controls"][1]["status"],"unverified")
        r=review(snap(state="Current WebView package is null"),POL)
        self.assertEqual(r["controls"][0]["status"],"not_matching")

    def test_service_preparation_pending_or_unavailable(self):
        for change,replacement,status in (("finished: 1","finished: 0","not_matching"),
                                           ("finished: 1","finished: 2","conflicting"),
                                           ("package dirty: false","package dirty: unknown","unverified"),
                                           ("relros started: 1","relros started: invalid","unverified")):
            with self.subTest(change=change):
                r=review(snap(state=STATE.replace(change,replacement)),POL)
                self.assertEqual(r["controls"][2]["status"],status)

    def test_package_policy_guards(self):
        for val in (["com.example.webview=0"],["android=1"],["com.example.webview=9223372036854775808"],
                    ["com.example.webview=1","com.example.webview=2"]):
            with self.subTest(val=val),self.assertRaises(ValueError):
                expected_policy(val)

    def test_truncated_or_malformed_inventory_fails_closed(self):
        for inv in (INV+"\nwarning", "x"*500000):
            self.assertEqual(review(snap(inv=inv),POL)["controls"][1]["status"],"unverified")

    def test_actual_cli_enforces_manifest_and_redacts(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp); raw=json.dumps(snap()).encode()
            (p/"after.json").write_bytes(raw)
            (p/"manifest.sha256.json").write_text(json.dumps({"after.json":hashlib.sha256(raw).hexdigest()}))
            cmd=[sys.executable,str(SCRIPT),temp,"--allow-provider",APP+"=5673"]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertNotIn(APP,r.stdout)
            self.assertNotIn("5673",r.stdout)
            (p/"after.json").write_bytes(raw+b" ")
            failed=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(failed.returncode,2)
            self.assertIn("does not match",failed.stderr)


class ArchivedWebView(unittest.TestCase):
    def run_archive(self, *, wrong_outer=False, wrong_inner=False, module=False):
        import zipfile
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'audit.zip'
            fields=snap()
            fields['serial']='PRIVATE-FIXTURE'
            blobs={'before.json':b'{}','after.json':json.dumps(fields).encode(),'findings.json':b'{}'}
            sums={n:hashlib.sha256(data).hexdigest() for n,data in blobs.items()}
            if wrong_inner:
                sums['after.json']='0'*64
            with zipfile.ZipFile(path,'w') as z:
                for n,data in blobs.items():
                    z.writestr('audit/fixture/'+n,data)
                z.writestr('audit/fixture/manifest.sha256.json',json.dumps(sums))
            sha='0'*64 if wrong_outer else hashlib.sha256(path.read_bytes()).hexdigest()
            entry=['-m','tools.review_webview'] if module else [str(SCRIPT)]
            return subprocess.run([sys.executable,'-B',*entry,str(path),'--archive-sha256',sha,
                                   '--allow-provider',APP+'=5673'],cwd=ROOT,text=True,capture_output=True)

    def test_direct_and_module_archive_workflow(self):
        for module in (False,True):
            r=self.run_archive(module=module)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(json.loads(r.stdout)['counts']['matches'],3)
            self.assertNotIn('PRIVATE-FIXTURE',r.stdout)

    def test_archive_digest_not_optional_in_archive_mode(self):
        self.assertEqual(self.run_archive(wrong_outer=True).returncode,2)

    def test_untrusted_snapshot_inside_archive_rejected(self):
        self.assertEqual(self.run_archive(wrong_inner=True).returncode,2)
