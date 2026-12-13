#!/usr/bin/env python3
"""Verify exact-scope Android qualification evidence across three CI emulator APIs."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import io
import json
from pathlib import Path
import sys
import zipfile
import zlib

from check_hardening import HEX, read_object
from verify_evidence_bundle import MAX_ARCHIVE, review_archive

APIS = ("35", "36", "37.2")
REQUIRED = (
    "boot", "install", "instrumentation", "audit", "postcondition_report",
    "installer_report", "network_policy_report", "webview_provider_report",
)
RESULT_LIMIT = 256 * 1024


def result_for(path, wanted):
    review_archive(path, wanted)
    with path.open("rb") as f:
        raw = f.read(MAX_ARCHIVE + 1)
    if len(raw) > MAX_ARCHIVE or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), wanted):
        raise ValueError("archive bytes changed")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        info = archive.getinfo("result.json")
        if info.file_size > RESULT_LIMIT:
            raise ValueError("result document exceeds limit")
        with archive.open(info) as f:
            doc = f.read(RESULT_LIMIT + 1)
    if len(doc) > RESULT_LIMIT:
        raise ValueError("result document exceeds limit")
    return read_object(doc)


def valid_result(report, requested):
    major, _, minor = requested.partition(".")
    reported_full = report.get("reported_full_sdk")
    reported_minor = report.get("reported_minor_sdk")
    exact = (reported_full == requested and reported_minor in ("", minor)) if minor else (
        reported_full in ("", requested, requested + ".0") and reported_minor in ("", "0"))
    image = report.get("image")
    checks = report.get("checks")
    digests = (report.get("apk_sha256"), report.get("test_apk_sha256"))
    return (report.get("requested_api") == requested and report.get("reported_sdk") == major
            and exact and isinstance(image, str) and image.split(";")[:2] == ["system-images", "android-"+requested]
            and len(image.split(";")) == 4 and report.get("result") == "pass"
            and isinstance(checks, dict) and all(checks.get(k) == "pass" for k in REQUIRED)
            and all(isinstance(h, str) and HEX.fullmatch(h) for h in digests))


def review(entries):
    matches = {}
    artifacts = set()
    for api in APIS:
        path, wanted = entries[api]
        doc = result_for(path, wanted)
        matches[api] = valid_result(doc, api)
        if matches[api]:
            artifacts.add((doc["apk_sha256"], doc["test_apk_sha256"]))
    coherent = all(matches.values()) and len(artifacts) == 1
    return {"schema": 1, "scope": "recorded_emulator_qualification_matrix",
            "verified_archives": len(entries), "all_api_results_match": all(matches.values()),
            "shared_app_and_test_apk_digests": coherent,
            "api_checks": {api: "matches" if matches[api] else "review" for api in APIS},
            "outcome": "matches" if coherent else "review"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle", nargs=3, action="append", required=True, metavar=("API", "SHA256", "ZIP"))
    a = p.parse_args(argv)
    entries, seen = {}, set()
    for api, expected, file in a.bundle:
        if api not in APIS or api in entries or expected in seen or not HEX.fullmatch(expected):
            p.error("specify each supported API with its distinct trusted SHA-256")
        entries[api] = (Path(file), expected)
        seen.add(expected)
    if set(entries) != set(APIS):
        p.error("all exact API evidence is required: 35, 36, 37.2")
    try:
        report = review(entries)
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile, RecursionError, zlib.error):
        print("Matrix unavailable: verify all three source archives and trusted hashes.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(report["outcome"] != "matches")


if __name__ == "__main__":
    raise SystemExit(main())
