# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from replay_android_audit_findings import assess, replay_report, snapshot

OBS=("selinux","device_policy","users","overlays","unknown_sources","overlay_access","packages","apex",
     "webview","owners","vpn","network","update_engine","security_providers","all_packages")


def data():
    return {"properties":{"ro.debuggable":"0","ro.build.type":"user",
                          "ro.build.version.security_patch":"2026-12-05"},
            "settings":{}, "observations":{k:{"status":"ok","output":"local private content"} for k in OBS}}


def serialized(d):
    return json.dumps(d).encode()


def export(rows):
    return serialized({"findings":rows,"intelligence_timestamp":None,"intel_sources":None})


class FindingsReplay(unittest.TestCase):
    def setUp(self):
        self.data=data()
        self.raw=serialized(self.data)
        self.rows=assess(self.data,None)

    def test_exact_replay(self):
        r=replay_report(self.raw,self.raw,export(self.rows))
        self.assertTrue(r["all_findings_match"])
        self.assertTrue(r["snapshot_bytes_equal"])
        self.assertEqual(r["observations"],len(OBS))
        self.assertEqual(r["replayed_findings"],len(self.rows))

    def test_wrong_status(self):
        self.rows[0]["status"]="not-recorded"
        self.assertFalse(replay_report(self.raw,self.raw,export(self.rows))["all_findings_match"])

    def test_wrong_detail(self):
        self.rows[0]["detail"]="unexpected"
        self.assertFalse(replay_report(self.raw,self.raw,export(self.rows))["all_findings_match"])

    def test_missing_row(self):
        self.rows.pop()
        r=replay_report(self.raw,self.raw,export(self.rows))
        self.assertFalse(r["all_findings_match"])
        self.assertEqual(r["replayed_findings"],r["recorded_findings"]+1)

    def test_snapshot_changed_even_when_final_finding_matches(self):
        self.data["settings"]["name"]="private"
        r=replay_report(serialized(self.data),self.raw,export(self.rows))
        self.assertFalse(r["snapshot_values_equal"])
        self.assertTrue(r["all_findings_match"])

    def test_snapshot_reencoded_is_not_exact_audit_only_capture(self):
        r=replay_report(json.dumps(self.data,sort_keys=True).encode(),self.raw,export(self.rows))
        self.assertFalse(r["snapshot_bytes_equal"])
        self.assertTrue(r["snapshot_values_equal"])

    def test_external_intelligence_export_is_not_replayed(self):
        with self.assertRaises(ValueError):
            replay_report(self.raw,self.raw,serialized({"findings":self.rows,
                          "intelligence_timestamp":"2026-12-13","intel_sources":[]}))

    def test_invalid_snapshot_shape(self):
        self.data["observations"]["selinux"]["output"]=[]
        with self.assertRaises(ValueError):
            snapshot(serialized(self.data))

    def test_duplicate_json_key_rejected(self):
        with self.assertRaises(ValueError):
            snapshot(b'{"properties":{},"properties":{},"settings":{},"observations":{}}')

    def test_cli_no_output_if_inputs_unverifiable(self):
        t=ROOT/"tools/replay_android_audit_findings.py"
        r=subprocess.run([sys.executable,"-B",str(t),"--metadata","not-there.json","--run-id","1",
                          "--head-sha","a"*40,"--bundle","35","a.zip","--bundle","36","b.zip",
                          "--bundle","37.2","c.zip"],capture_output=True,check=False)
        self.assertEqual(r.returncode,2)
        self.assertEqual(r.stdout,b"")
        self.assertNotIn(b"not-there",r.stderr)
