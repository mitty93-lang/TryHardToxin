"""Defensive checks for the offline hardening review entry point."""
from datetime import date
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.check_hardening import RULES, evaluate, read_object

SCRIPT=Path(__file__).resolve().parents[1]/"tools"/"check_hardening.py"

class HardeningReviewTests(unittest.TestCase):
    def setUp(self):
        self.record={"settings":{f"global:{name}":value for _,name,value in RULES},
                     "properties":{"ro.build.fingerprint":"private-fingerprint","ro.product.model":"private-model"}}

    def test_configured_controls(self):
        self.assertEqual(evaluate(self.record)["counts"],{"matches":4,"not_matching":0,"unverified":0})

    def test_unset_or_malformed_never_pass(self):
        self.record["settings"].update({"global:package_verifier_enable":"null",
                                        "global:adb_wifi_enabled":"1",
                                        "global:ota_disable_automatic_update":False})
        self.assertEqual(evaluate(self.record)["counts"],{"matches":1,"not_matching":1,"unverified":2})

    def test_optional_platform_date_and_selinux_scope(self):
        self.record["observations"]={"selinux":{"status":"unavailable","output":"Enforcing"}}
        self.record["properties"]["ro.build.version.security_patch"]="2026-10-01"
        r=evaluate(self.record,True,date(2026,10,2))
        self.assertEqual(r["counts"],{"matches":4,"not_matching":1,"unverified":6})
        self.assertEqual(r["controls"][-2]["status"],"unverified")

    def test_invalid_patch_is_unknown(self):
        self.record["properties"]["ro.build.version.security_patch"]="2026-02-31"
        self.assertEqual(evaluate(self.record,patch_floor=date(2026,1,1))["controls"][-1]["status"],"unverified")

    def test_duplicate_keys_fail_closed(self):
        with self.assertRaises(ValueError):
            read_object(b'{"settings":{"global:adb_wifi_enabled":"1","global:adb_wifi_enabled":"0"}}')

    def test_cli_uses_manifest_and_redacts_device_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            raw=json.dumps(self.record).encode()
            (p/"after.json").write_bytes(raw)
            (p/"manifest.sha256.json").write_text(json.dumps({"after.json":hashlib.sha256(raw).hexdigest()}))
            cmd=[sys.executable,str(SCRIPT),str(p)]
            good=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(good.returncode,0,good.stderr)
            self.assertNotIn("private-",good.stdout)
            mismatch=subprocess.run([*cmd,"--include-trust"],capture_output=True,text=True)
            self.assertEqual(mismatch.returncode,1,mismatch.stderr)
            (p/"after.json").write_bytes(raw+b" ")
            bad=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(bad.returncode,2)
            self.assertIn("does not match",bad.stderr)
