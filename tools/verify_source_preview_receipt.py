#!/usr/bin/env python3
"""Bind an independently trusted release receipt and checksum row to a source ZIP."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import io
import json
from pathlib import Path
import re
import sys
import zipfile
import zlib

from audit_source_preview_changes import MAX_ARCHIVE, archive_path, check_archive
from build_source_preview import MANIFEST
from check_hardening import HEX, read_object
from review_qualification_run_binding import HEAD_RE

MAX_RECEIPT = 64 * 1024
SEMVER = re.compile(r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}")
PATH_RE = re.compile(r"source-previews/[a-z0-9][a-z0-9-]{0,90}/(TryHardToxin-[a-z0-9][a-z0-9.-]{0,115}-source-preview\.zip)")


def read_regular(path, cap):
    if path.is_symlink() or not path.is_file():
        raise ValueError("must be a regular file")
    with path.open("rb") as handle:
        raw = handle.read(cap + 1)
    if len(raw) > cap:
        raise ValueError("statement too large")
    return raw


def verify(receipt_path, receipt_sha, expected_commit, sums_path, zip_path):
    if not HEX.fullmatch(receipt_sha) or not HEAD_RE.fullmatch(expected_commit):
        raise ValueError("trusted receipt hash or expected commit invalid")
    raw = read_regular(receipt_path, MAX_RECEIPT)
    if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), receipt_sha):
        raise ValueError("receipt digest mismatch")
    receipt = read_object(raw)
    source = receipt.get("source_zip")
    loc = PATH_RE.fullmatch(source) if isinstance(source, str) else None
    sha, version, count, full_size, manifest_sha = (
        receipt.get(k) for k in ("sha256", "version", "source_files", "bytes", "packaged_manifest_sha256"))
    if (receipt.get("channel") != "source-preview" or receipt.get("production_apk") is not False
            or receipt.get("artifact_commit") != expected_commit or loc is None
            or loc.group(1) != zip_path.name
            or not isinstance(version, str) or not SEMVER.fullmatch(version)
            or not loc.group(1).endswith(f"-v{version}-source-preview.zip")
            or type(count) is not int or not 1 <= count <= 2048
            or type(full_size) is not int or not 0 < full_size <= MAX_ARCHIVE
            or not isinstance(sha, str) or not HEX.fullmatch(sha)
            or not isinstance(manifest_sha, str) or not HEX.fullmatch(manifest_sha)):
        raise ValueError("inconsistent receipt identity, source name or metadata")
    lines = read_regular(sums_path, 512).decode("ascii").splitlines()
    # Accept the two forms emitted by standard sha256sum; this product expects one package row.
    if len(lines) != 1 or lines[0] not in (f"{sha}  {zip_path.name}", f"{sha} *{zip_path.name}"):
        raise ValueError("published checksum row differs")
    archive = archive_path(zip_path, sha)
    if len(archive) != full_size:
        raise ValueError("archive does not match recorded byte count")
    payloads = check_archive(archive)
    if len(payloads) != count:
        raise ValueError("source file count differs")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        if not hmac.compare_digest(hashlib.sha256(z.read(MANIFEST)).hexdigest(), manifest_sha):
            raise ValueError("packaged manifest digest differs")
    return {"schema": 1, "scope": "distributed_source_preview",
            "outcome": "verified", "artifact_commit": expected_commit, "version": version,
            "source_files_verified": count, "archive_bytes": full_size,
            "archive_sha256": sha, "packaged_manifest_sha256": manifest_sha,
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--receipt", required=True, type=Path)
    p.add_argument("--receipt-sha256", required=True)
    p.add_argument("--expected-commit", required=True)
    p.add_argument("--checksums", required=True, type=Path)
    p.add_argument("--archive", required=True, type=Path)
    a = p.parse_args(argv)
    try:
        report = verify(a.receipt, a.receipt_sha256, a.expected_commit, a.checksums, a.archive)
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, RecursionError, zipfile.BadZipFile,
            zlib.error, NotImplementedError):
        print("Source preview receipt could not be verified. Check the trusted receipt, checksum row and original ZIP.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
