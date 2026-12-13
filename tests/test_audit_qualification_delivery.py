# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from audit_qualification_delivery import BASE, EXPECTED_REPO, FILES, JOBS, PREFIX, TRACKS, WORKFLOW_ID, audit

RUN = 123
HEAD = "a"*40


class DeliveryAudit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.summary = Path(tmp.name) / "summary.zip"
        with zipfile.ZipFile(self.summary, "w") as nz:
            nz.writestr("tracks.json", json.dumps({"tracks": dict.fromkeys(TRACKS, "success"),
                                                  "engineering_checks_passed": True,
                                                  "production_qualified": False}))
        self.run = {"id": RUN, "name": "Qualification", "workflow_id": WORKFLOW_ID,
                    "jobs_url": BASE + f"{RUN}/jobs", "status": "completed", "conclusion": "success"}
        self.jobs = {"jobs": [{"id": i, "name": name, "run_id": RUN, "status": "completed",
                               "conclusion": "success"} for i, name in enumerate(JOBS, 1)]}
        self.art = {"artifacts": []}
        for i, name in enumerate(FILES, 100):
            url = PREFIX + str(i)
            aggregate = name == "qualification-summary"
            raw = self.summary.read_bytes() if aggregate else str(i).encode()
            self.art["artifacts"].append({"id": i, "name": name, "url": url,
                "archive_download_url": url + "/zip", "digest": "sha256:" + hashlib.sha256(raw).hexdigest(),
                "size_in_bytes": len(raw), "expired": False, "workflow_run": {"id": RUN,
                "repository_id": EXPECTED_REPO, "head_repository_id": EXPECTED_REPO, "head_branch": "main",
                "head_sha": HEAD}})

    def result(self):
        return audit(self.run, self.jobs, self.art, RUN, HEAD, self.summary)

    def test_success(self):
        result = self.result()
        self.assertEqual(result["outcome"], "delivery_record_matches")
        self.assertEqual(result["verified_artifact_zip_count"], 1)
        self.assertEqual(len(result["jobs"]), 9)
        self.assertEqual(len(result["artifacts"]), 10)
        self.assertFalse(result["production_qualified"])

    def test_missing_emulator_job(self):
        self.jobs["jobs"].pop(5)
        p = self.result()
        self.assertEqual(p["jobs"]["emulator (35)"], "unrecorded")
        self.assertFalse(p["aggregate_matches_jobs"]["EMULATOR"])
        self.assertEqual(p["outcome"], "review")

    def test_missing_artifact(self):
        self.art["artifacts"].pop(0)
        p = self.result()
        self.assertEqual(p["artifacts"][FILES[0]], "unrecorded")
        self.assertEqual(p["outcome"], "review")

    def test_expired_artifact(self):
        self.art["artifacts"][0]["expired"] = True
        p = self.result()
        self.assertEqual(p["artifacts"][FILES[0]], "expired")
        self.assertEqual(p["outcome"], "review")

    def test_wrong_commit(self):
        self.art["artifacts"][0]["workflow_run"]["head_sha"] = "b"*40
        with self.assertRaises(ValueError):
            self.result()

    def test_wrong_job_run(self):
        self.jobs["jobs"][0]["run_id"] = RUN + 1
        with self.assertRaises(ValueError):
            self.result()

    def test_wrong_workflow(self):
        self.run["workflow_id"] += 1
        with self.assertRaises(ValueError):
            self.result()

    def test_partial_listing(self):
        self.jobs["total_count"] = 12
        with self.assertRaises(ValueError):
            self.result()

    def test_summary_tampered(self):
        self.summary.write_bytes(b"x")
        with self.assertRaises(ValueError):
            self.result()

    def test_duplicate_job(self):
        self.jobs["jobs"] += self.jobs["jobs"][:1]
        with self.assertRaises(ValueError):
            self.result()

    def test_no_archive_is_not_qualified(self):
        p = audit(self.run, self.jobs, self.art, RUN, HEAD, None)
        self.assertEqual(p["outcome"], "review")
        self.assertEqual(p["verified_artifact_zip_count"], 0)
