#!/usr/bin/env python3
"""Emit portable sha256sum rows for an independently verified preview catalogue."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
from pathlib import Path
import sys

from verify_source_preview_registry import inspect


def lines(report):
    if report["outcome"] != "supported_records_verified" or not report["verified"]:
        raise ValueError("the modern catalogue must verify without any issues")
    rows = sorted((item["archive"], item["sha256"]) for item in report["verified"].values())
    return "".join(f"{digest}  {path}\n" for path, digest in rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--expect-manifest-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        output = lines(inspect(args.root, args.expect_manifest_sha256))
    except (OSError, ValueError, RuntimeError, RecursionError):
        parser.exit(2, "Checksum export rejected: recheck the trusted manifest and preview catalogue.\n")
    sys.stdout.buffer.write(output.encode("ascii"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
