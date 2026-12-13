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
from review_android_build_contract import inspect, review, validate_policy

ROOT_BUILD = (ROOT/"android/build.gradle").read_text()
APP_BUILD = (ROOT/"android/app/build.gradle").read_text()
POLICY = {"schema": 1, "compile_sdk": 35, "min_sdk": 26, "target_sdk": 35,
          "java_source": 17, "java_target": 17, "android_gradle_plugin": "8.9.2",
          "instrumentation": {"androidx.test:runner": "1.6.2", "androidx.test.ext:junit": "1.2.1",
                              "androidx.test:core": "1.6.1"}}


class Contract(unittest.TestCase):
    def check(self, app=APP_BUILD, root=ROOT_BUILD):
        return review(inspect(root, app), validate_policy(POLICY))

    def test_real_project_declarations(self):
        result = self.check()
        self.assertEqual(result["outcome"], "matches_approved")
        self.assertFalse(result["production_qualified"])
        self.assertEqual(len(result["declared"]["instrumentation"]), 3)

    def test_literal_sdk_drift(self):
        result = self.check(APP_BUILD.replace("targetSdk 35", "targetSdk 34"))
        self.assertEqual(result["outcome"], "review")
        self.assertEqual(result["differences"]["target_sdk"], {"declared": 34, "approved": 35})

    def test_invalid_sdk_order(self):
        result = self.check(APP_BUILD.replace("minSdk 26", "minSdk 36"))
        self.assertFalse(result["sdk_levels_ordered"])

    def test_comments_do_not_supply_declarations(self):
        result = self.check(APP_BUILD.replace("compileSdk 35", "/* compileSdk 25 */ compileSdk 35 // ignored"))
        self.assertEqual(result["outcome"], "matches_approved")

    def test_duplicate_sdk(self):
        with self.assertRaises(ValueError):
            self.check(APP_BUILD.replace("targetSdk 35", "targetSdk 35; targetSdk 34"))

    def test_dynamic_sdk(self):
        with self.assertRaises(ValueError):
            self.check(APP_BUILD.replace("compileSdk 35", "compileSdk systemValue(35)"))

    def test_dynamic_dependency(self):
        with self.assertRaises(ValueError):
            self.check(APP_BUILD.replace("runner:1.6.2", "runner:1.+"))

    def test_unreviewed_external_block_would_not_be_silently_accepted(self):
        with self.assertRaises(ValueError):
            self.check(APP_BUILD + "\nafterEvaluate { compileSdk 30 }\n")

    def test_agp_drift(self):
        result = self.check(root=ROOT_BUILD.replace("8.9.2", "8.9.1"))
        self.assertEqual(result["differences"]["android_gradle_plugin"]["declared"], "8.9.1")

    def test_cli_reports_success_and_exit_drift(self):
        with tempfile.TemporaryDirectory() as scratch:
            d = Path(scratch)
            policy = d/"policy.json"
            policy.write_text(json.dumps(POLICY))
            source = d/"build.gradle"
            args = [sys.executable,"-B",str(ROOT/"tools/review_android_build_contract.py"),
                    "--root-build",str(ROOT/"android/build.gradle"),"--app-build",str(source),
                    "--policy",str(policy)]
            source.write_text(APP_BUILD)
            self.assertEqual(subprocess.run(args, capture_output=True, check=False).returncode, 0)
            source.write_text(APP_BUILD.replace("targetSdk 35", "targetSdk 34"))
            self.assertEqual(subprocess.run(args, capture_output=True, check=False).returncode, 1)
