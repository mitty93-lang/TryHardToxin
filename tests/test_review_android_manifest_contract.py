# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from review_android_manifest_contract import compare, inspect

ACTUAL = (ROOT / "android/app/src/main/AndroidManifest.xml").read_bytes()
BASE = ROOT / "source-previews/android-backup-policy/v0.1.0/manifest-policy.json"
POLICY = json.loads(BASE.read_text())


class Contract(unittest.TestCase):
    def review(self, data=ACTUAL):
        return compare(inspect(data), POLICY)

    def test_actual(self):
        result = self.review()
        self.assertEqual(result["outcome"], "matches_approved")
        self.assertTrue(result["every_component_export_explicit"])
        self.assertFalse(result["production_qualified"])

    def test_new_permission(self):
        result = self.review(ACTUAL.replace(b"<application ", b'<uses-permission android:name="android.permission.INTERNET"/><application '))
        self.assertEqual(result["differences"]["permissions"]["added"], ["uses-permission:android.permission.INTERNET"])

    def test_backup_drift(self):
        result = self.review(ACTUAL.replace(b'allowBackup="false"', b'allowBackup="true"'))
        self.assertEqual(result["differences"]["app"]["changed"], ["allowBackup"])

    def test_transfer_policy_reference_drift(self):
        result = self.review(ACTUAL.replace(b'@xml/backup_rules"', b'@xml/other_rules"'))
        self.assertEqual(result["differences"]["app"]["changed"], ["dataExtractionRules"])

    def test_remove_binding_permission(self):
        result = self.review(ACTUAL.replace(b' android:permission="android.permission.BIND_JOB_SERVICE"', b""))
        self.assertEqual(result["differences"]["components"]["changed"], ["service:.GuardianJob"])

    def test_implicit_export(self):
        result = self.review(ACTUAL.replace(b' android:exported="true"', b"", 1))
        self.assertFalse(result["every_component_export_explicit"])
        self.assertEqual(result["outcome"], "review")

    def test_data_filter_drift(self):
        result = self.review(ACTUAL.replace(b"</intent-filter>", b'<data android:scheme="https"/></intent-filter>', 1))
        self.assertEqual(result["differences"]["components"]["changed"], ["activity:.MainActivity"])

    def test_doc_type_and_external_entity_rejected(self):
        with self.assertRaises(ValueError):
            inspect(b'<!DOCTYPE manifest [<!ENTITY text "inert">]>' + ACTUAL)

    def test_unresolved_export(self):
        with self.assertRaises(ValueError):
            inspect(ACTUAL.replace(b'exported="true"', b'exported="${exported}"', 1))

    def test_duplicate_component(self):
        with self.assertRaises(ValueError):
            inspect(ACTUAL.replace(b"</application>", b'<service android:name=".GuardianJob"/></application>'))

    def test_unknown_child_rejected(self):
        with self.assertRaises(ValueError):
            inspect(ACTUAL.replace(b"</application>", b'<unknown/></application>'))

    def test_cli_exit_diff(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"changed.xml"
            path.write_bytes(ACTUAL.replace(b'allowBackup="false"', b'allowBackup="true"'))
            run = subprocess.run([sys.executable,"-B",str(ROOT/"tools/review_android_manifest_contract.py"),
                                  "--manifest",str(path),"--policy",str(BASE)], capture_output=True, check=False)
            self.assertEqual(run.returncode, 1)
            self.assertEqual(json.loads(run.stdout)["outcome"], "review")
