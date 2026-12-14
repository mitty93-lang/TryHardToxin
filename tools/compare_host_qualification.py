#!/usr/bin/env python3
"""Compare verified host qualification outcomes for the same trusted source."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import sys
import zipfile
import zlib

from verify_host_qualification import STAGES, inspect, verified_bytes


def compare(before, after, manifest):
    if manifest is None:
        raise ValueError("trusted source manifest required")
    left, right = (inspect(verified_bytes(path, digest), manifest)
                   for path, digest in (before, after))
    changes = [{"stage": stage, "before": left["stages"][stage],
                "after": right["stages"][stage]}
               for stage in STAGES if left["stages"][stage] != right["stages"][stage]]
    return {"schema": 1, "source_manifest_sha256": manifest,
            "before_checkpoint": left["checkpoint_state"],
            "after_checkpoint": right["checkpoint_state"],
            "before_outcome": left["outcome"], "after_outcome": right["outcome"],
            "changes": changes, "production_qualified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for side in ("before", "after"):
        parser.add_argument(side, type=Path)
        parser.add_argument("--" + side + "-sha256", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        result = compare((args.before, args.before_sha256),
                         (args.after, args.after_sha256), args.manifest_sha256)
    except (OSError, ValueError, EOFError, RuntimeError, zipfile.BadZipFile, zlib.error):
        print("Comparison failed: check both trusted archive hashes and their common source manifest.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["after_outcome"] == "verified_pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
