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
from review_android_admin_declarations import check

ACTUAL = ROOT/"android/app/src/main/AndroidManifest.xml"
RES = ROOT/"android/app/src/main/res"
POLICY_PATH = ROOT/"source-previews/android-admin-declaration-review/v0.1.0/admin-policy.json"
POLICY = json.loads(POLICY_PATH.read_text())


class AdminContract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dest = Path(tmp.name)
        self.manifest = dest/"AndroidManifest.xml"
        self.manifest.write_bytes(ACTUAL.read_bytes())
        self.res = dest/"res"
        (self.res/"xml").mkdir(parents=True)
        self.admin = self.res/"xml/admin.xml"
        self.admin.write_bytes((RES/"xml/admin.xml").read_bytes())

    def compare(self):
        return check(self.manifest, self.res, POLICY)

    def test_real_canonical(self):
        result = check(ACTUAL, RES, POLICY)
        self.assertTrue(result["required_receiver_guards"])
        self.assertEqual(result["declared"]["grants"], {"xml": []})
        self.assertEqual(result["outcome"], "matches_approved")

    def test_unexpected_grant(self):
        self.admin.write_text("<device-admin><uses-policies><watch-login/></uses-policies></device-admin>")
        result = self.compare()
        self.assertEqual(result["outcome"], "review")
        self.assertEqual(result["differences"]["grants"]["declared"], {"xml": ["watch-login"]})

    def test_extra_variant(self):
        d = self.res/"xml-v35"
        d.mkdir()
        (d/"admin.xml").write_bytes(self.admin.read_bytes())
        self.assertIn("xml-v35", self.compare()["differences"]["grants"]["declared"])

    def test_wrong_binding(self):
        raw = self.manifest.read_bytes()
        self.manifest.write_bytes(raw.replace(b"android.permission.BIND_DEVICE_ADMIN", b"android.permission.OTHER"))
        self.assertFalse(self.compare()["required_receiver_guards"])

    def test_wrong_action(self):
        raw = self.manifest.read_bytes()
        self.manifest.write_bytes(raw.replace(b"android.app.action.DEVICE_ADMIN_ENABLED", b"android.app.action.OTHER"))
        self.assertFalse(self.compare()["required_receiver_guards"])

    def test_unresolved_resource(self):
        raw = self.manifest.read_bytes()
        self.manifest.write_bytes(raw.replace(b"@xml/admin", b"@xml/missing"))
        with self.assertRaises(ValueError):
            self.compare()

    def test_missing_default(self):
        d = self.res/"xml-v35"
        d.mkdir()
        self.admin.rename(d/"admin.xml")
        with self.assertRaises(ValueError):
            self.compare()

    def test_duplicate_grant(self):
        self.admin.write_text("<device-admin><uses-policies><watch-login/><watch-login/></uses-policies></device-admin>")
        with self.assertRaises(ValueError):
            self.compare()

    def test_xml_declaration_rejected(self):
        self.admin.write_text('<!DOCTYPE device-admin [<!ENTITY content "text">]><device-admin><uses-policies/></device-admin>')
        with self.assertRaises(ValueError):
            self.compare()

    def test_cli_review(self):
        self.admin.write_text("<device-admin><uses-policies><watch-login/></uses-policies></device-admin>")
        r = subprocess.run([sys.executable, "-B", str(ROOT/"tools/review_android_admin_declarations.py"),
                            "--manifest", str(self.manifest), "--res-dir", str(self.res),
                            "--policy", str(POLICY_PATH)], capture_output=True, check=False)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)["outcome"], "review")
