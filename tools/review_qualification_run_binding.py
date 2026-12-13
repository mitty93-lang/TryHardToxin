#!/usr/bin/env python3
"""Bind offline Android qualification ZIPs to one intended public Actions run."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import re
import sys
import zipfile
import zlib

from check_hardening import HEX, read_object
from review_android_qualification_matrix import APIS, review
from verify_evidence_bundle import MAX_ARCHIVE

META_LIMIT = 1024 * 1024
EXPECTED_REPO = 1494655768
PREFIX = "https://api.github.com/repos/mitty93-lang/TryHardToxin/actions/artifacts/"
HEAD_RE = re.compile(r"[0-9a-f]{40}")
NAMES = {"emulator-evidence-" + api: api for api in APIS}


def valid_id(n):
    return type(n) is int and 0 < n < 2**63


def metadata(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular metadata file")
    with path.open("rb") as source:
        data = source.read(META_LIMIT + 1)
    if len(data) > META_LIMIT:
        raise ValueError("metadata exceeds size limit")
    return read_object(data)


def bind(doc, run_id, head_sha):
    if not valid_id(run_id) or not isinstance(head_sha, str) or not HEAD_RE.fullmatch(head_sha):
        raise ValueError("invalid intended workflow identity")
    entries = doc.get("artifacts")
    count = doc.get("total_count")
    if not isinstance(entries, list) or type(count) is not int or not 3 <= count <= 256 or len(entries) != count:
        raise ValueError("expected complete artifact response, including all pages")
    result, ids, digests = {}, set(), set()
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str):
            raise ValueError("invalid artifact entry")
        name = entry["name"]
        if name not in NAMES:
            continue
        api = NAMES[name]
        artifact_id = entry.get("id")
        size = entry.get("size_in_bytes")
        hash_field = entry.get("digest")
        run = entry.get("workflow_run")
        if not (valid_id(artifact_id) and type(size) is int and 1 <= size <= MAX_ARCHIVE
                and isinstance(hash_field, str) and hash_field.startswith("sha256:")
                and HEX.fullmatch(hash_field[7:]) and isinstance(run, dict)):
            raise ValueError("artifact record lacks identity, byte size, digest or workflow information")
        expected_url = PREFIX + str(artifact_id)
        if entry.get("url") != expected_url or entry.get("archive_download_url") != expected_url + "/zip":
            raise ValueError("artifact API repository or object identity differs")
        if not (valid_id(run.get("id")) and run["id"] == run_id
                and valid_id(run.get("repository_id")) and run["repository_id"] == EXPECTED_REPO
                and valid_id(run.get("head_repository_id")) and run["head_repository_id"] == EXPECTED_REPO
                and run.get("head_branch") == "main" and run.get("head_sha") == head_sha):
            raise ValueError("artifact is not bound to the intended canonical run and commit")
        digest = hash_field[7:]
        if api in result or artifact_id in ids or digest in digests:
            raise ValueError("duplicate qualification scope, artifact ID or archive digest")
        ids.add(artifact_id)
        digests.add(digest)
        result[api] = (artifact_id, size, digest)
    if set(result) != set(APIS):
        raise ValueError("required qualification artifacts are missing")
    return result


def assess(doc, run_id, head_sha, archives):
    records = bind(doc, run_id, head_sha)
    if set(archives) != set(APIS):
        raise ValueError("exact API archives required")
    entries = {}
    for api in APIS:
        path = archives[api]
        _, expected_size, digest = records[api]
        if path.is_symlink() or not path.is_file() or path.stat().st_size != expected_size:
            raise ValueError("qualification archive size differs or path is not a regular file")
        entries[api] = (path, digest)
    matrix = review(entries)
    return {"schema": 1, "scope": "canonical_android_ci_run_binding",
            "workflow_run": run_id, "head_sha": head_sha, "workflow_metadata_matches": True,
            "archive_ids": {api: records[api][0] for api in APIS},
            "matrix": matrix, "outcome": matrix["outcome"], "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metadata", type=Path, required=True)
    p.add_argument("--run-id", type=int, required=True)
    p.add_argument("--head-sha", required=True)
    p.add_argument("--bundle", nargs=2, action="append", required=True, metavar=("API", "ZIP"))
    a = p.parse_args(argv)
    inputs = {}
    for api, path in a.bundle:
        if api not in APIS or api in inputs:
            p.error("specify each exact API 35, 36, 37.2 once")
        inputs[api] = Path(path)
    try:
        result = assess(metadata(a.metadata), a.run_id, a.head_sha, inputs)
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile, RecursionError, zlib.error):
        print("Run binding unavailable: check the trusted metadata, intended main commit and original ZIPs.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(result["outcome"] != "matches")


if __name__ == "__main__":
    raise SystemExit(main())

