#!/usr/bin/env python3
"""Distinguish new verified releases from changes to existing preview packages."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path

from verify_source_preview_registry import inspect


def delta(before, after):
    if any(report["outcome"] != "supported_records_verified"
           for report in (before, after)):
        raise ValueError("both modern preview catalogues must verify cleanly")
    left, right = before["verified"], after["verified"]
    added = sorted(right.keys() - left.keys())
    removed = sorted(left.keys() - right.keys())
    changed = sorted(p for p in left.keys() & right.keys() if left[p] != right[p])
    return {"schema": 1, "before_count": len(left), "after_count": len(right),
            "added": added, "removed": removed, "changed": changed,
            "append_only": not (removed or changed),
            "before_legacy_receipts": len(before["legacy_receipts"]),
            "after_legacy_receipts": len(after["legacy_receipts"]),
            "production_qualified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for side in ("before", "after"):
        parser.add_argument(side, type=Path)
        parser.add_argument("--" + side + "-manifest-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        result = delta(inspect(args.before, args.before_manifest_sha256),
                       inspect(args.after, args.after_manifest_sha256))
    except (OSError, ValueError, RuntimeError, RecursionError):
        parser.exit(2, "Comparison rejected: supply both trusted manifest hashes and valid preview catalogues.\n")
    print(json.dumps(result, indent=2))
    return 0 if result["append_only"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
