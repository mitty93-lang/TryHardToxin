"""Offline negative/control tests for update assurance; no ADB commands."""
# SPDX-License-Identifier: MIT
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
PROG=ROOT/"tools"/"update_assurance.py"

def raw(data):
    return json.dumps(data).encode()

def hexdigest(data):
    return sha256(data).hexdigest()

class UpdateAssuranceTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.audit=self.root/"audit"
        self.audit.mkdir()
        # Inert control fixture, not OEM evidence.
        self.device={"manufacturer":"Google","device":"example_phone",
                     "fingerprint":"google/example_phone/example_phone:17/Example/42:user/release-keys"}
        self.props={"ro.product.manufacturer":self.device["manufacturer"],
                    "ro.product.device":self.device["device"],
                    "ro.build.fingerprint":self.device["fingerprint"],
                    "ro.build.version.security_patch":"2026-11-05"}
        self.advisory={"schema":1,"identity":self.device.copy(),
                     "publication_date":"2026-12-05","review_date":"2026-12-10",
                     "material_sha256":hexdigest(b"offline isolated control"),
                     "url":"https://source.android.com/docs/security/bulletin/pixel",
                     "patch_floors":{"os":"2026-12-05"},"webview_floors":{}}
        self.source=self.root/"source.html"
        self.source.write_bytes(b"offline isolated control")
        self.binding=self.root/"advisory.json"

    def make_audit(self,body=None):
        path=self.audit/"after.json"
        path.write_bytes(body if body is not None else raw({"time":"2026-12-13T20:00:00+00:00",
                                                          "properties":self.props,
                                                          "observations":{}}))
        manifest=self.audit/"manifest.sha256.json"
        manifest.write_bytes(raw({"after.json":hexdigest(path.read_bytes())}))
        return hexdigest(manifest.read_bytes())

    def execute(self,pin,*flags):
        return subprocess.run([sys.executable,"-B",str(PROG),str(self.audit),"--manifest-sha256",pin,
                               "--as-of","2026-12-15",*flags],capture_output=True,text=True,check=False)

    def flags(self):
        payload=raw(self.advisory)
        self.binding.write_bytes(payload)
        return ("--advisory",str(self.binding),"--advisory-sha256",hexdigest(payload),
                "--advisory-source",str(self.source))

    def accepted_review(self,run):
        self.assertEqual(run.returncode,1,run.stderr)
        result=json.loads(run.stdout)
        self.assertEqual(result["outcome"],"review_required")
        self.assertEqual(set(result["layers"]),{"os","vendor","boot","webview","google_play_system"})
        self.assertNotIn(self.device["fingerprint"],run.stdout)
        return result

    def test_missing_layers_remain_explicit_review(self):
        r=self.accepted_review(self.execute(self.make_audit()))
        self.assertEqual(r["layers"]["os"]["reported_date"],"2026-11-05")
        self.assertEqual(r["layers"]["boot"]["state"],"unresolved_date_missing")
        self.assertEqual(r["layers"]["google_play_system"]["state"],
                         "unresolved_companion_does_not_observe_system_update_date")

    def test_wrong_build_does_not_apply_floor(self):
        self.advisory["identity"]["fingerprint"]="google/other/build"
        r=self.accepted_review(self.execute(self.make_audit(),*self.flags()))
        self.assertEqual(r["binding"],"unresolved_advisory_target_mismatch")
        self.assertIsNone(r["layers"]["os"]["advisory_floor"])

    def test_exact_reviewed_fixture_advisory_still_cannot_claim_complete(self):
        r=self.accepted_review(self.execute(self.make_audit(),*self.flags()))
        self.assertEqual(r["binding"],"reviewed_exact_build_binding")
        self.assertEqual(r["layers"]["os"]["state"],"reported_below_floor")
        self.assertEqual(r["layers"]["vendor"]["state"],"unresolved_date_missing")

    def test_stale_binding_does_not_apply_floor(self):
        self.advisory.update(review_date="2026-09-05",publication_date="2026-09-01",
                             patch_floors={"os":"2026-09-05"})
        r=self.accepted_review(self.execute(self.make_audit(),*self.flags()))
        self.assertEqual(r["binding"],"unresolved_advisory_review_outside_freshness_window")

    def test_source_attestation_detects_changed_bytes(self):
        flags=self.flags()
        self.source.write_bytes(b"different data")
        r=self.execute(self.make_audit(),*flags)
        self.assertEqual(r.returncode,2)
        self.assertEqual(r.stdout,"")

    def test_malformed_audit_and_unanchored_manifest_rejected(self):
        bad_body=self.make_audit(b'{"time":"abc","time":"untrusted"}')
        self.assertEqual(self.execute(bad_body).returncode,2)
        self.make_audit()
        self.assertEqual(self.execute("0"*64).returncode,2)

    def test_invalid_oem_domain_and_missing_source_rejected(self):
        pin=self.make_audit()
        self.advisory["url"]="https://source.android.com.invalid/docs/security/bulletin/pixel"
        self.assertEqual(self.execute(pin,*self.flags()).returncode,2)
        self.assertEqual(self.execute(pin,"--advisory",str(self.binding)).returncode,2)
