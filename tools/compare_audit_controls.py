#!/usr/bin/env python3
"""Compare supported hardening controls before and after an authorized Android audit."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import sys
import zipfile
import zlib

from check_hardening import HEX, evaluate, load_bytes, read_object, reported_day

from verify_evidence_bundle import load_single_audit_snapshots

STATES = ("improved", "regressed", "unchanged_match", "unchanged_mismatch", "not_comparable")


def compare(folder, trust=False, floor=None, *, archive_sha=None):
    if archive_sha is None:
        manifest = read_object(load_bytes(folder / "manifest.sha256.json"))
        snapshots = {}
        for name in ("before.json", "after.json"):
            wanted = manifest.get(name)
            if not isinstance(wanted, str) or not HEX.fullmatch(wanted):
                raise ValueError("missing or invalid snapshot digest")
            data = load_bytes(folder / name)
            if not hmac.compare_digest(hashlib.sha256(data).hexdigest(), wanted):
                raise ValueError("snapshot SHA-256 mismatch")
            snapshots[name] = data
    else:
        snapshots = load_single_audit_snapshots(folder, archive_sha, compare=True)
    tables = []
    for name in ("before.json", "after.json"):
        obj = read_object(snapshots[name])
        if not isinstance(obj.get("settings"), dict):
            raise ValueError("snapshot missing settings object")
        tables.append({r["control"]: r["status"] for r in evaluate(obj, trust, floor)["controls"]})
    before, after = tables
    rows = []
    for control, previous in before.items():
        current = after[control]
        if "unverified" in (previous, current):
            state = "not_comparable"
        elif previous != current:
            state = "improved" if current == "matches" else "regressed"
        elif current == "matches":
            state = "unchanged_match"
        else:
            state = "unchanged_mismatch"
        rows.append({"control": control, "before": previous, "after": current, "transition": state})
    counts = {s: sum(row["transition"] == s for row in rows) for s in STATES}
    return {"schema": 1, "scope": "android_reported_control_comparison",
            "counts": counts, "controls": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report_dir", type=Path, help="one authorized audit folder or a verified single-audit ZIP")
    p.add_argument("--archive-sha256", help="independently trusted SHA-256 of the archive")
    p.add_argument("--counts-only", action="store_true", help="omit per-control rows for sharing")
    p.add_argument("--include-trust", action="store_true", help="include reported platform controls")
    p.add_argument("--min-framework-patch", metavar="YYYY-MM-DD",
                   help="include one explicit framework patch floor for both snapshots")
    args = p.parse_args(argv)
    floor = reported_day(args.min_framework_patch)
    if args.min_framework_patch is not None and floor is None:
        p.error("framework patch floor must be a valid YYYY-MM-DD date")
    try:
        result = compare(args.report_dir, args.include_trust, floor, archive_sha=args.archive_sha256)
    except (OSError, ValueError, RecursionError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error, NotImplementedError):
        print("Comparison unavailable: verify both snapshot files and their receipt.", file=sys.stderr)
        return 2
    if args.counts_only:
        result.pop("controls")
    print(json.dumps(result, indent=2))
    return int(bool(result["counts"]["regressed"] or result["counts"]["not_comparable"]))


if __name__ == "__main__":
    raise SystemExit(main())
