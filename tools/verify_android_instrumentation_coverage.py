#!/usr/bin/env python3
"""Verify executed suite counts from same-run Android instrumentation evidence."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile
import zlib

from review_android_qualification_matrix import APIS, result_for, valid_result
from review_qualification_run_binding import bind, metadata
from verify_evidence_bundle import MAX_ARCHIVE

MAX_LOG = 256 * 1024
SUITE = re.compile(r"[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*){1,15}")
SUITE_LINE = re.compile(r"([A-Za-z_][A-Za-z_0-9.]*)\s*:\s*(\.{1,2048})")
DURATION = re.compile(r"Time:\s+[0-9]{1,6}(?:\.[0-9]{1,9})?")
PASSED = re.compile(r"OK \(([1-9][0-9]{0,4}) (test|tests)\)")
FAILED = re.compile(r"Tests run:\s*([0-9]{1,5}),\s*Failures:\s*([1-9][0-9]{0,4})")


def parse_log(text):
    rows = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not rows:
        raise ValueError("empty instrumentation summary")
    fail = FAILED.fullmatch(rows[-1])
    if fail is not None:
        executed, failures = map(int, fail.groups())
        if failures > executed or "FAILURES!!!" not in rows:
            raise ValueError("inconsistent failed summary")
        return {"status": "failed", "executed": executed, "failures": failures, "suites": {}}
    final = PASSED.fullmatch(rows[-1])
    if final is None or len(rows) < 3 or not DURATION.fullmatch(rows[-2]):
        raise ValueError("unsupported or incomplete compact runner output")
    n = int(final[1])
    if final[2] != ("test" if n == 1 else "tests"):
        raise ValueError("inconsistent terminal count notation")
    suites = {}
    for row in rows[:-2]:
        found = SUITE_LINE.fullmatch(row)
        if not found or not SUITE.fullmatch(found[1]) or len(found[1]) > 200 or found[1] in suites:
            raise ValueError("unsupported, skipped or repeated suite line")
        suites[found[1]] = len(found[2])
    if sum(suites.values()) != n:
        raise ValueError("terminal count disagrees with suite progress")
    return {"status": "passed", "executed": n, "failures": 0, "suites": suites}


def policy_counts(doc):
    if (set(doc) != {"schema", "suites"} or type(doc["schema"]) is not int or doc["schema"] != 1
            or not isinstance(doc["suites"], dict) or not 1 <= len(doc["suites"]) <= 48):
        raise ValueError("unsupported count policy")
    for key, value in doc["suites"].items():
        if not SUITE.fullmatch(key) or len(key) > 200 or type(value) is not int or not 1 <= value <= 2048:
            raise ValueError("invalid suite policy")
    return doc["suites"]


def log_for(path, size, wanted):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError("not the expected evidence ZIP")
    report = result_for(path, wanted)
    with path.open("rb") as source:
        data = source.read(MAX_ARCHIVE + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != wanted:
        raise ValueError("archive changed before log read")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        info = archive.getinfo("instrumentation.log")
        if not 1 <= info.file_size <= MAX_LOG:
            raise ValueError("compact runner summary exceeds byte bounds")
        with archive.open(info) as source:
            raw = source.read(MAX_LOG + 1)
    if len(raw) > MAX_LOG:
        raise ValueError("compact runner summary oversized")
    return report, parse_log(raw.decode("utf-8"))


def verify(doc, run_id, head, archives, expected):
    records = bind(doc, run_id, head)
    if set(archives) != set(APIS):
        raise ValueError("exact emulator scope set required")
    by_api = {}
    for api in APIS:
        _, size, wanted = records[api]
        report, log = log_for(archives[api], size, wanted)
        by_api[api] = dict(log, exact_scope_passed=valid_result(report, api),
                           expected_executed_suites_match=log["status"] == "passed" and log["suites"] == expected)
    complete = all(v["exact_scope_passed"] and v["expected_executed_suites_match"] for v in by_api.values())
    return {"schema": 1, "scope": "canonical_android_instrumentation_counts", "run_id": run_id,
            "head_sha": head, "api_results": by_api,
            "recorded_test_executions": sum(v["executed"] for v in by_api.values()),
            "outcome": "matches_expected_counts" if complete else "review", "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metadata", required=True, type=Path)
    p.add_argument("--run-id", required=True, type=int)
    p.add_argument("--head-sha", required=True)
    p.add_argument("--policy", required=True, type=Path)
    p.add_argument("--bundle", action="append", nargs=2, required=True, metavar=("API", "ZIP"))
    a = p.parse_args(argv)
    try:
        paths = {api: Path(file) for api, file in a.bundle}
        if len(a.bundle) != len(paths):
            raise ValueError("duplicate API evidence")
        result = verify(metadata(a.metadata), a.run_id, a.head_sha, paths, policy_counts(metadata(a.policy)))
    except (OSError, ValueError, RuntimeError, KeyError, EOFError, RecursionError, zipfile.BadZipFile,
            zlib.error, NotImplementedError):
        print("Instrumentation coverage unavailable: check the original archives and expected compact runner summaries.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return int(result["outcome"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
