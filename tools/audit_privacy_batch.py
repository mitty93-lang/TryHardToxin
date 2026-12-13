#!/usr/bin/env python3
"""Summarize authorized audit archives without extracting files or exposing report values."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import io
import json
from pathlib import Path
import sys
import zipfile
import zlib

from audit_privacy_digest import (
    AUDIT, FINDINGS, FINDING_BUCKETS, OBSERVATION_BUCKETS, parse, summarize_reports,
)
from check_hardening import HEX, MAX_BYTES
from verify_evidence_bundle import MAX_ARCHIVE, RECEIPT, review_archive

MAX_BATCH = 24
MAX_REPORTS = 192


def summarize_archive(path, expected):
    review_archive(path, expected)
    # Re-read through one bounded byte snapshot. Revalidate the trusted SHA before
    # consuming any member, so a replaced file cannot pass the first verification.
    if path.is_symlink() or not path.is_file():
        raise ValueError("archive is not a regular file")
    with path.open("rb") as f:
        raw = f.read(MAX_ARCHIVE + 1)
    if len(raw) > MAX_ARCHIVE or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), expected):
        raise ValueError("archive changed after verification")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        folders = sorted(record.filename.rsplit("/", 1)[0]
                         for record in archive.infolist()
                         if record.filename.startswith("audit/") and record.filename.endswith("/" + RECEIPT))
        result = []
        for folder in folders:
            payloads = []
            for name in (AUDIT, FINDINGS):
                info = archive.getinfo(f"{folder}/{name}")
                if info.file_size > MAX_BYTES:
                    raise ValueError("audit document exceeds batch byte cap")
                with archive.open(info) as entry:
                    data = entry.read(MAX_BYTES + 1)
                if len(data) > MAX_BYTES:
                    raise ValueError("audit document exceeds batch byte cap")
                payloads.append(parse(data))
            result.append(summarize_reports(*payloads))
        return result


def batch(entries):
    if not 1 <= len(entries) <= MAX_BATCH:
        raise ValueError("invalid number of archives")
    seen = set()
    observations = dict.fromkeys(OBSERVATION_BUCKETS, 0)
    findings = dict.fromkeys(FINDING_BUCKETS, 0)
    count = 0
    for path, sha in entries:
        if not isinstance(sha, str) or not HEX.fullmatch(sha) or sha in seen:
            raise ValueError("expected distinct trusted archive digests")
        seen.add(sha)
        for report in summarize_archive(path, sha):
            count += 1
            if count > MAX_REPORTS:
                raise ValueError("too many completed reports")
            for label in observations:
                observations[label] += report["observations"][label]
            for label in findings:
                findings[label] += report["findings"][label]
    return {"schema": 1, "scope": "shareable_android_audit_archive_counts",
            "archives": len(entries), "completed_audits": count,
            "observations": observations, "findings": findings,
            "totals": {"observations": sum(observations.values()), "findings": sum(findings.values())}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", action="append", nargs=2, required=True, metavar=("ZIP", "SHA256"))
    args = p.parse_args(argv)
    try:
        result = batch([(Path(path), sha) for path, sha in args.archive])
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, RecursionError,
            zipfile.BadZipFile, zlib.error, NotImplementedError):
        print("Audit batch unavailable: check the original archive bytes, trusted hashes, and audit reports.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
