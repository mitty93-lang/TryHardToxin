#!/usr/bin/env python3
"""Verify and reproduce a saved source-preview ZIP without running its contents."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import io
import json
from pathlib import Path
import tempfile
import zipfile
import zlib

from build_source_preview import archive_bytes
from verify_source_preview_receipt import MANIFEST, archive_path, check_archive, materialize


def reproduce(path, trusted_sha):
    raw = archive_path(path, trusted_sha)
    hashes = check_archive(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as original:
        methods = {item.compress_type for item in original.infolist()}
    if not methods <= {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED} or len(methods) != 1:
        raise ValueError("not a supported single-method preview")
    stored = methods == {zipfile.ZIP_STORED}
    with tempfile.TemporaryDirectory(prefix="tryhard-rebuild-") as temp:
        source = Path(temp) / "source"
        materialize(raw, {*hashes, MANIFEST}, source)
        rebuilt, count = archive_bytes(source, stored=stored)
    return {"schema": 1, "exact_archive_bytes": raw == rebuilt,
            "source_files_verified": count, "published_sha256": trusted_sha,
            "rebuilt_sha256": hashlib.sha256(rebuilt).hexdigest(),
            "compression": "stored" if stored else "deflate",
            "local_compression_runtime": None if stored else zlib.ZLIB_RUNTIME_VERSION,
            "production_qualified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--expect-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        report = reproduce(args.archive, args.expect_sha256)
    except (OSError, ValueError, EOFError, RuntimeError, zipfile.BadZipFile, zlib.error):
        parser.exit(2, "Rebuild not verified: check the trusted ZIP hash and archive format.\n")
    print(json.dumps(report, indent=2))
    return 0 if report["exact_archive_bytes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
