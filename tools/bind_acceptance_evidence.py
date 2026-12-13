#!/usr/bin/env python3
"""Bind case-specific recorded acceptance evidence to exact, confined local artifact bytes."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hmac
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from acceptance import specification
from check_hardening import HEX, read_object
from source_integrity import MAX_FILE, MAX_TOTAL, measure, parse as validate_paths

MAX_LEDGER = 512 * 1024
RESULTS = {"pass", "fail", "blocked", "not_run"}


def planned():
    return {row["id"]: tuple(row["required"]) for row in specification()}


def read_ledger(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("ledger must be regular")
    with path.open("rb") as handle:
        data = handle.read(MAX_LEDGER + 1)
    if len(data) > MAX_LEDGER:
        raise ValueError("ledger size exceeds limit")
    return read_object(data)


def verify_rows(doc, build, stages):
    if (not isinstance(build, str) or not HEX.fullmatch(build) or
            set(doc) != {"schema", "build", "entries"} or type(doc["schema"]) is not int
            or doc["schema"] != 1 or doc["build"] != build):
        raise ValueError("ledger does not belong to expected build")
    rows = doc["entries"]
    if not isinstance(rows, list) or len(rows) > sum(map(len, stages.values())):
        raise ValueError("unexpected row count")
    paths, by_slot = {}, {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"id", "stage", "artifact", "sha256", "result"}:
            raise ValueError("unsupported evidence entry")
        case, stage, path, sha, result = (row[k] for k in ("id", "stage", "artifact", "sha256", "result"))
        if not all(isinstance(v, str) for v in (case, stage, path, sha, result)):
            raise ValueError("invalid result or evidence field")
        slot = case, stage
        if case not in stages or stage not in stages[case] or slot in by_slot or result not in RESULTS:
            raise ValueError("unknown, duplicate or unreviewed qualification stage")
        if path in paths and paths[path] != sha:
            raise ValueError("same evidence artifact claims conflicting digests")
        paths[path] = sha
        by_slot[slot] = (path, result)
    if paths:
        validate_paths(json.dumps(paths).encode("utf-8"))
    return paths, by_slot


def bind(doc, expected_build, root):
    stages = planned()
    paths, slots = verify_rows(doc, expected_build, stages)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected ordinary evidence directory")
    root = root.resolve()
    verified = set()
    left = MAX_TOTAL
    for name, want in sorted(paths.items()):
        try:
            count, seen = measure(root, name, min(left, MAX_FILE))
            left -= count
            if hmac.compare_digest(seen, want):
                verified.add(name)
        except (OSError, ValueError, RuntimeError):
            continue
    by_result = {"missing": 0, "unverified_artifact": 0, "recorded_pass": 0,
                 "recorded_fail": 0, "recorded_blocked": 0, "recorded_not_run": 0}
    cases = {}
    for case, group in stages.items():
        cases[case] = {}
        for stage in group:
            entry = slots.get((case, stage))
            status = "missing" if entry is None else "unverified_artifact" if entry[0] not in verified else "recorded_" + entry[1]
            cases[case][stage] = status
            by_result[status] += 1
    complete = by_result["recorded_pass"] == sum(by_result.values())
    return {"schema": 1, "scope": "local_acceptance_evidence_binding",
            "build_sha256": expected_build, "case_count": len(stages), "stage_count": sum(by_result.values()),
            "distinct_files_verified": len(verified),
            "counts": by_result, "case_evidence": cases,
            "outcome": "recorded_evidence_present" if complete else "review",
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ledger", type=Path, required=True)
    p.add_argument("--expected-build-sha256", required=True)
    p.add_argument("--evidence-root", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        r = bind(read_ledger(a.ledger), a.expected_build_sha256, a.evidence_root)
    except (OSError, ValueError, RuntimeError, RecursionError):
        print("Acceptance evidence unavailable: check the expected build, ledger and local evidence directory.", file=sys.stderr)
        return 2
    print(json.dumps(r, sort_keys=True, indent=2))
    return int(r["outcome"] != "recorded_evidence_present")


if __name__ == "__main__":
    raise SystemExit(main())
