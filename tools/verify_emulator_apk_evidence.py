#!/usr/bin/env python3
"""Match actual archived emulator APK bytes to the reports of one exact canonical CI run."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import zipfile
import zlib

from check_hardening import HEX
from review_android_qualification_matrix import APIS, result_for, valid_result
from review_qualification_run_binding import EXPECTED_REPO, PREFIX, bind, metadata, valid_id
from verify_evidence_bundle import digest

MAX_APK_ZIP = 64 * 1024 * 1024
MAX_APK = 48 * 1024 * 1024
MEMBERS = {"debug/app-debug.apk": "apk_sha256",
           "androidTest/debug/app-debug-androidTest.apk": "test_apk_sha256"}


def compiled_record(doc, run, head, prior):
    rows = [x for x in doc["artifacts"] if x["name"] == "emulator-apks"]
    if len(rows) != 1:
        raise ValueError("unexpected compiled APK artifact count")
    row = rows[0]
    aid, size, sha, r = (row.get(k) for k in ("id", "size_in_bytes", "digest", "workflow_run"))
    if (not valid_id(aid) or type(size) is not int or not 0 < size <= MAX_APK_ZIP
            or not isinstance(sha, str) or not sha.startswith("sha256:") or not HEX.fullmatch(sha[7:])
            or not isinstance(r, dict)):
        raise ValueError("invalid compiled artifact metadata")
    url = PREFIX + str(aid)
    if (row.get("url") != url or row.get("archive_download_url") != url + "/zip"
            or r.get("head_branch") != "main" or r.get("head_sha") != head
            or any(not valid_id(r.get(k)) or r[k] != v for k, v in
                   (("id", run), ("repository_id", EXPECTED_REPO), ("head_repository_id", EXPECTED_REPO)))
            or aid in {item[0] for item in prior.values()} or sha[7:] in {item[2] for item in prior.values()}):
        raise ValueError("compiled APK artifact is not distinct or bound to the intended run")
    return aid, size, sha[7:]


def inspect_apk_hashes(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        lib = {}
        for entry in archive.infolist():
            name = entry.filename
            if (name != entry.orig_filename or name not in MEMBERS or name in lib or entry.is_dir()
                    or not 0 < entry.file_size <= MAX_APK or entry.flag_bits & 1
                    or stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG)
                    or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                raise ValueError("unexpected or unsafe emulator archive member")
            lib[name] = entry
        if set(lib) != set(MEMBERS):
            raise ValueError("exact app and instrumentation APK pair missing")
        observed = {}
        for name, entry in lib.items():
            with archive.open(entry) as script:
                observed[MEMBERS[name]] = digest(script, MAX_APK)
        if len(set(observed.values())) != len(observed):
            raise ValueError("app and instrumentation APKs are identical")
    return observed


def read_archive(path, size, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular archive")
    with path.open("rb") as archive:
        data = archive.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("archive size or SHA-256 mismatch")
    return data


def compare_reports(actual, reports):
    checks = {}
    for api in APIS:
        report = reports[api]
        checks[api] = {"exact_emulator_scope_passed": valid_result(report, api),
                       "app_apk_matches": actual["apk_sha256"] == report.get("apk_sha256"),
                       "test_apk_matches": actual["test_apk_sha256"] == report.get("test_apk_sha256")}
    return checks


def run_check(doc, run, head, archive_path, evidence):
    reports = bind(doc, run, head)
    aid, size, sha = compiled_record(doc, run, head, reports)
    hashes = inspect_apk_hashes(read_archive(archive_path, size, sha))
    if set(evidence) != set(APIS):
        raise ValueError("exact evidence matrix required")
    recorded = {}
    for api in APIS:
        _, stated_size, wanted = reports[api]
        f = evidence[api]
        if f.is_symlink() or not f.is_file() or f.stat().st_size != stated_size:
            raise ValueError("evidence archive size differs")
        recorded[api] = result_for(f, wanted)
    checks = compare_reports(hashes, recorded)
    return {"schema": 1, "scope": "canonical_debug_apk_emulator_evidence",
            "run_id": run, "head_sha": head, "apk_artifact_id": aid,
            "compiled_member_sha256": hashes, "verified_emulator_archives": len(recorded), "api_checks": checks,
            "outcome": "recorded_build_matches" if all(all(v.values()) for v in checks.values()) else "review",
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metadata", type=Path, required=True)
    p.add_argument("--run-id", type=int, required=True)
    p.add_argument("--head-sha", required=True)
    p.add_argument("--compiled-zip", type=Path, required=True)
    p.add_argument("--bundle", nargs=2, action="append", metavar=("API", "ZIP"), required=True)
    a = p.parse_args(argv)
    try:
        paths = {api: Path(f) for api, f in a.bundle}
        if len(a.bundle) != len(paths):
            raise ValueError("duplicate exact API scope")
        report = run_check(metadata(a.metadata), a.run_id, a.head_sha, a.compiled_zip, paths)
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile,
            zlib.error, NotImplementedError, RecursionError):
        print("Evidence match unavailable: check the trusted run metadata and four original archives.", file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True, indent=2))
    return int(report["outcome"] != "recorded_build_matches")


if __name__ == "__main__":
    raise SystemExit(main())
