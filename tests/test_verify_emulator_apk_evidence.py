# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
import warnings
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from verify_emulator_apk_evidence import (APIS, EXPECTED_REPO, MEMBERS, PREFIX, compare_reports,
                                         compiled_record, inspect_apk_hashes, read_archive)
from review_android_qualification_matrix import REQUIRED

RUN = 123
HEAD = "a"*40
FILES = list(MEMBERS)


def wrapped(files):
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as z:
        for name, b in files:
            z.writestr(name, b)
    return raw.getvalue()


def real_hashes():
    return inspect_apk_hashes(wrapped([(FILES[0], b"app bytes"), (FILES[1], b"test bytes")]))


def reports(actual):
    return {api: {"requested_api": api, "reported_sdk": api.split(".")[0],
                  "reported_full_sdk": api, "reported_minor_sdk": api.partition(".")[2],
                  "image": f"system-images;android-{api};google_apis;x86_64", "result": "pass",
                  "checks": dict.fromkeys(REQUIRED, "pass"), **actual} for api in APIS}


def meta():
    url = PREFIX + "10"
    return {"artifacts": [{"id": 10, "name": "emulator-apks", "digest": "sha256:"+"b"*64,
                            "url": url, "archive_download_url": url+"/zip", "size_in_bytes": 123,
                            "workflow_run": {"id": RUN, "head_sha": HEAD, "head_branch": "main",
                                             "repository_id": EXPECTED_REPO, "head_repository_id": EXPECTED_REPO}}]}


class MatchTests(unittest.TestCase):
    def test_exact_pair_real_hash(self):
        result = real_hashes()
        self.assertEqual(result["apk_sha256"], hashlib.sha256(b"app bytes").hexdigest())
        self.assertEqual(result["test_apk_sha256"], hashlib.sha256(b"test bytes").hexdigest())

    def test_unexpected_names(self):
        with self.assertRaises(ValueError):
            inspect_apk_hashes(wrapped([(FILES[0], b"a"), (FILES[1], b"b"), ("notes.txt", b"c")]))

    def test_missing_member(self):
        with self.assertRaises(ValueError):
            inspect_apk_hashes(wrapped([(FILES[0], b"a")]))

    def test_duplicate_member(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            raw = wrapped([(FILES[0], b"a"), (FILES[1], b"b"), (FILES[1], b"c")])
        with self.assertRaises(ValueError):
            inspect_apk_hashes(raw)

    def test_identical_app_and_test_rejected(self):
        with self.assertRaises(ValueError):
            inspect_apk_hashes(wrapped([(FILES[0], b"a"), (FILES[1], b"a")]))

    def test_same_run_artifact(self):
        self.assertEqual(compiled_record(meta(), RUN, HEAD, {}), (10, 123, "b"*64))

    def test_foreign_run_artifact(self):
        with self.assertRaises(ValueError):
            compiled_record(meta(), RUN+1, HEAD, {})

    def test_hash_only_does_not_override_scope(self):
        actual = real_hashes()
        evid = reports(actual)
        evid["37.2"]["reported_full_sdk"] = "37"
        result = compare_reports(actual, evid)
        self.assertTrue(result["37.2"]["app_apk_matches"])
        self.assertFalse(result["37.2"]["exact_emulator_scope_passed"])

    def test_one_wrong_test_digest(self):
        actual = real_hashes()
        evid = reports(actual)
        evid["36"]["test_apk_sha256"] = "c"*64
        result = compare_reports(actual, evid)
        self.assertTrue(result["36"]["app_apk_matches"])
        self.assertFalse(result["36"]["test_apk_matches"])
        self.assertTrue(result["35"]["test_apk_matches"])

    def test_transport_hash_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"a.zip"
            p.write_bytes(b"x")
            with self.assertRaises(ValueError):
                read_archive(p, 1, "0"*64)
