# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import copy
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from review_qualification_trend import APIS, REQUIRED, compare, exact_platform


def reports():
    return {api: {"requested_api": api, "reported_sdk": api.split(".")[0],
                  "reported_minor_sdk": api.partition(".")[2], "reported_full_sdk": api,
                  "image": "system-images;android-" + api + ";google_apis;x86_64",
                  "build_fingerprint": "not-to-be-disclosed", "result": "pass",
                  "apk_sha256": "a" * 64, "test_apk_sha256": "b" * 64,
                  "checks": {key: "pass" for key in REQUIRED},
                  "postcondition_review": {"schema": 1, "controls": [
                      {"control": "debuggable_off", "status": "not_matching"}]}}
            for api in APIS}


class Trend(unittest.TestCase):
    def setUp(self):
        self.old = reports()
        self.new = copy.deepcopy(self.old)

    def result(self):
        return compare(self.old, self.new)

    def test_same_and_private(self):
        p = self.result()
        self.assertEqual(p["outcome"], "no_observed_regression")
        self.assertNotIn("not-to-be-disclosed", str(p))
        self.assertFalse(p["production_qualified"])
        self.assertEqual([v["unchanged_recorded_controls"] for v in p["apis"].values()], [1]*3)

    def test_lost_pass_and_unrecorded_distinct(self):
        del self.new["36"]["checks"]["install"]
        self.new["36"]["checks"]["boot"] = "fail"
        p = self.result()
        self.assertEqual(p["outcome"], "review")
        self.assertEqual(p["apis"]["36"]["lost_passes"], ["boot", "install"])
        self.assertEqual(p["apis"]["36"]["stages"]["boot"], ["pass", "fail"])
        self.assertEqual(p["apis"]["36"]["stages"]["install"], ["pass", "unrecorded"])

    def test_restored(self):
        self.old["37.2"]["checks"]["boot"] = "fail"
        self.assertEqual(self.result()["apis"]["37.2"]["new_passes"], ["boot"])

    def test_control_removed(self):
        self.new["35"]["postcondition_review"]["controls"].clear()
        self.assertEqual(self.result()["apis"]["35"]["changed_controls"], {
            "debuggable_off": ["not_matching", "unrecorded"]})

    def test_changed_control(self):
        self.new["35"]["postcondition_review"]["controls"][0]["status"] = "matches"
        self.assertEqual(self.result()["apis"]["35"]["changed_controls"], {
            "debuggable_off": ["not_matching", "matches"]})

    def test_duplicate_control_rejected(self):
        controls = self.new["35"]["postcondition_review"]["controls"]
        controls.extend(controls[:])
        with self.assertRaises(ValueError):
            self.result()

    def test_changed_digest_not_disclosed(self):
        self.new["35"]["apk_sha256"] = "c" * 64
        p = self.result()
        self.assertEqual(p["apis"]["35"]["app_apk"], "changed")
        self.assertNotIn("c" * 64, str(p))
        self.assertEqual(p["outcome"], "no_observed_regression")

    def test_image_fingerprint(self):
        self.new["35"]["build_fingerprint"] = "new-id"
        self.new["35"]["image"] = "system-images;android-35;default;x86_64"
        p = self.result()
        self.assertEqual(p["outcome"], "review")
        self.assertEqual(p["apis"]["35"]["image"], "changed")
        self.assertEqual(p["apis"]["35"]["fingerprint"], "changed")

    def test_exact_platform(self):
        self.new["37.2"]["reported_full_sdk"] = "37"
        self.assertFalse(exact_platform(self.new["37.2"], "37.2"))
        self.assertEqual(self.result()["outcome"], "review")

    def test_cli_no_metadata(self):
        tool = Path(__file__).resolve().parents[1] / "tools" / "review_qualification_trend.py"
        args = [sys.executable, "-B", str(tool), "--base", "never-there.json", "1",
                "a"*40, "a.zip", "b.zip", "c.zip", "--candidate", "never-there.json",
                "2", "b"*40, "d.zip", "e.zip", "f.zip"]
        result = subprocess.run(args, capture_output=True, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(b"never-there", result.stderr)
