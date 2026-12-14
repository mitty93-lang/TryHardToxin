from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
from check_android_network_trust import inspect

MAIN = ROOT/"android/app/src/main"


class NetworkTrust(unittest.TestCase):
    def test_real_policy_is_system_only(self):
        r=inspect(MAIN)
        self.assertEqual(r["configured_trust_anchors"], ["system"])
        self.assertFalse(r["declares_internet_permission"])
        self.assertFalse(r["runtime_qualified"])

    def test_user_ca_and_debug_override_rejected(self):
        for old, new in [('src="system"', 'src="user"'),
                         ('</network-security-config>', '<debug-overrides/></network-security-config>')]:
            with self.subTest(old=old), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)/"main"
                shutil.copytree(MAIN,root)
                policy=root/"res/xml/network_trust.xml"
                policy.write_text(policy.read_text().replace(old,new),encoding="utf-8")
                with self.assertRaises(ValueError):
                    inspect(root)

    def test_unapproved_internet_permission_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"main"
            shutil.copytree(MAIN,root)
            manifest=root/"AndroidManifest.xml"
            manifest.write_text(manifest.read_text().replace("<application ",'<uses-permission android:name="android.permission.INTERNET"/><application '),encoding="utf-8")
            with self.assertRaises(ValueError):
                inspect(root)
