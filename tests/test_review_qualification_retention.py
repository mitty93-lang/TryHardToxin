# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
from review_qualification_retention import EXPECTED_REPO, FILES, PREFIX, instant, review

RUN=123
HEAD="a"*40


def fixture():
    rows=[]
    for i,name in enumerate(FILES,1):
        url=PREFIX+str(i)
        rows.append({"id":i,"name":name,"digest":"sha256:"+"a"*64,"size_in_bytes":1,
                     "url":url,"archive_download_url":url+"/zip","expired":False,
                     "created_at":"2026-12-12T00:00:00Z","expires_at":"2026-12-20T00:00:00Z",
                     "workflow_run":{"id":RUN,"head_sha":HEAD,"head_branch":"main",
                                     "head_repository_id":EXPECTED_REPO,"repository_id":EXPECTED_REPO}})
    return {"artifacts":rows,"total_count":len(rows)}


class Retention(unittest.TestCase):
    def setUp(self):
        self.doc=fixture()

    def check(self, as_of="2026-12-13T00:00:00Z", due="2026-12-16T00:00:00Z", buffer=24):
        return review(self.doc,RUN,HEAD,instant(as_of),instant(due),buffer)

    def test_all_past_deadline(self):
        result=self.check()
        self.assertEqual(result["outcome"],"recorded_past_deadline")
        self.assertEqual(result["counts"]["recorded_past_deadline"],10)
        self.assertEqual(result["earliest_recorded_future_expiry"],"2026-12-20T00:00:00Z")
        self.assertFalse(result["artifact_availability_checked"])

    def test_exact_deadline_is_not_retained(self):
        result=self.check(due="2026-12-20T00:00:00Z")
        self.assertEqual(result["outcome"],"review")
        self.assertEqual(result["counts"]["expires_by_review_deadline"],10)

    def test_expiry_in_buffer(self):
        result=self.check(due="2026-12-19T12:00:00Z")
        self.assertEqual(result["counts"]["within_preservation_buffer"],10)

    def test_already_expired_from_timestamp(self):
        result=self.check(as_of="2026-12-20T00:00:00Z",due="2026-12-21T00:00:00Z")
        self.assertEqual(result["counts"]["expired"],10)
        self.assertIsNone(result["earliest_recorded_future_expiry"])

    def test_service_expired_flag_retained(self):
        self.doc["artifacts"][0]["expired"]=True
        result=self.check()
        self.assertEqual(result["counts"]["expired"],1)
        self.assertEqual(result["outcome"],"review")

    def test_not_created_as_of(self):
        result=self.check(as_of="2026-12-11T00:00:00Z")
        self.assertEqual(result["counts"]["not_created_as_of"],10)

    def test_missing_record_distinguished_from_partial_listing(self):
        self.doc["artifacts"].pop()
        with self.assertRaises(ValueError):
            self.check()
        self.doc["total_count"]-=1
        self.assertEqual(self.check()["counts"]["unrecorded"],1)

    def test_foreign_run(self):
        self.doc["artifacts"][0]["workflow_run"]["id"]=789
        with self.assertRaises(ValueError):
            self.check()

    def test_timestamp_shape(self):
        for value in ("2026-12-12T00:00:00", "2026-02-30T00:00:00Z", "2026-12-12T00:00:00-06:00"):
            with self.assertRaises(ValueError):
                instant(value)

    def test_invalid_lifetime(self):
        self.doc["artifacts"][0]["expires_at"]="2026-12-11T00:00:00Z"
        with self.assertRaises(ValueError):
            self.check()

    def test_output_excludes_digest_urls(self):
        output=json.dumps(self.check())
        self.assertNotIn(PREFIX,output)
        self.assertNotIn("sha256:",output)
