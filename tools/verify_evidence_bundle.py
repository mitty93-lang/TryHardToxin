#!/usr/bin/env python3
"""Verify a TryHardToxin CI evidence ZIP offline without extracting it."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import io
import hmac
import json
from pathlib import Path
import re
import stat
import sys
import zipfile
import zlib

if __package__:
    from .check_hardening import HEX, MAX_BYTES, read_object
else:
    from check_hardening import HEX, MAX_BYTES, read_object

MAX_ARCHIVE = 128 * 1024 * 1024
MAX_MEMBER = 32 * 1024 * 1024
MAX_MANIFEST = 64 * 1024
MAX_MEMBERS = 256
MAX_EXPANDED = 256 * 1024 * 1024
CHUNK = 64 * 1024
SEGMENT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,119}")
REQUIRED = {"before.json", "after.json", "findings.json"}
RECEIPT = "manifest.sha256.json"


def digest(stream, cap):
    checksum = hashlib.sha256()
    size = 0
    while block := stream.read(CHUNK):
        size += len(block)
        if size > cap:
            raise ValueError("byte limit exceeded")
        checksum.update(block)
    return checksum.hexdigest()


def review_archive(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected one regular ZIP file")
    with path.open("rb") as file:
        # Verify and parse through the same open handle; never extract members.
        if not hmac.compare_digest(digest(file, MAX_ARCHIVE), expected):
            raise ValueError("archive SHA-256 does not match trusted digest")
        file.seek(0)
        with zipfile.ZipFile(file) as archive:
            members = archive.infolist()
            if not 1 <= len(members) <= MAX_MEMBERS:
                raise ValueError("archive member count outside limits")
            if sum(i.file_size for i in members) > MAX_EXPANDED:
                raise ValueError("archive expanded size exceeds limit")
            by_name = {}
            folded = set()
            for member in members:
                name = member.orig_filename
                if member.is_dir():
                    # CI's evidence archive represents directories implicitly.
                    raise ValueError("directory entries are not supported")
                nodes = name.split("/")
                if (len(nodes) > 3 or not all(SEGMENT.fullmatch(x) for x in nodes)
                        or name.casefold() in folded or name != member.filename):
                    raise ValueError("unsafe or ambiguous archive member")
                folded.add(name.casefold())
                kind = stat.S_IFMT(member.external_attr >> 16)
                if (kind not in (0, stat.S_IFREG) or member.flag_bits & 1
                        or member.file_size > MAX_MEMBER
                        or member.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                    raise ValueError("unsupported archive member")
                by_name[name] = member
            prefixes = {name.rsplit("/", 1)[0] for name in by_name
                        if name.startswith("audit/") and name.endswith("/" + RECEIPT)}
            if not prefixes:
                raise ValueError("no audit manifests found")
            if any(len(p.split("/")) != 2 for p in prefixes):
                raise ValueError("unexpected audit layout")
            for name in by_name:
                if "/" in name and name.rsplit("/", 1)[0] not in prefixes:
                    raise ValueError("member outside recognized audit folder")
            audit_files = 0
            for prefix in sorted(prefixes):
                info = by_name[prefix + "/" + RECEIPT]
                if info.file_size > MAX_MANIFEST:
                    raise ValueError("audit manifest exceeds limit")
                with archive.open(info) as stream:
                    contents = stream.read(MAX_MANIFEST + 1)
                if len(contents) > MAX_MANIFEST:
                    raise ValueError("audit manifest exceeds limit")
                manifest = read_object(contents)
                actual = {name.rsplit("/", 1)[1] for name in by_name
                          if name.startswith(prefix + "/")} - {RECEIPT}
                if set(manifest) != actual or REQUIRED - actual:
                    raise ValueError("audit manifest does not cover exactly the audit files")
                for name, wanted in manifest.items():
                    if not isinstance(wanted, str) or not HEX.fullmatch(wanted):
                        raise ValueError("invalid audit member digest")
                    with archive.open(by_name[prefix + "/" + name]) as stream:
                        if not hmac.compare_digest(digest(stream, MAX_MEMBER), wanted):
                            raise ValueError("audit member SHA-256 mismatch")
                    audit_files += 1
            for name, info in by_name.items():
                if "/" not in name:
                    # Reaching EOF verifies the ZIP CRC for each top-level file.
                    with archive.open(info) as stream:
                        digest(stream, MAX_MEMBER)
        file.seek(0)
        if not hmac.compare_digest(digest(file, MAX_ARCHIVE), expected):
            raise ValueError("archive changed during verification")
    return {"schema": 1, "outcome": "verified", "sha256": expected,
            "audit_folders": len(prefixes), "audit_files_verified": audit_files,
            "top_level_files_checked": sum("/" not in name for name in by_name)}


def load_single_audit_snapshots(path, expected, *, compare=False):
    review_archive(path, expected)
    with path.open("rb") as stream:
        raw = stream.read(MAX_ARCHIVE + 1)
    if len(raw) > MAX_ARCHIVE or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("archive no longer matches the trusted digest")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        manifest_names = [name for name in archive.namelist()
                          if name.startswith("audit/") and name.endswith("/" + RECEIPT)]
        if len(manifest_names) != 1:
            raise ValueError("select an archive containing exactly one completed audit")
        folder = manifest_names[0].rsplit("/", 1)[0]
        output = {}
        for name in ("after.json", "before.json") if compare else ("after.json",):
            member = archive.getinfo(f"{folder}/{name}")
            if member.file_size > MAX_BYTES:
                raise ValueError("saved audit exceeds byte limit")
            with archive.open(member) as stream:
                data = stream.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError("saved audit exceeds byte limit")
            output[name] = data
        return output


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip", type=Path)
    p.add_argument("--sha256", required=True, help="64 lowercase hex digits from an independently trusted record")
    a = p.parse_args(argv)
    if not HEX.fullmatch(a.sha256):
        p.error("--sha256 must be a 64-digit lowercase hex digest")
    try:
        report = review_archive(a.zip, a.sha256)
    except (OSError, ValueError, RuntimeError, EOFError, RecursionError, zipfile.BadZipFile, zlib.error) as exc:
        reason = str(exc) if type(exc) is ValueError and not isinstance(exc, UnicodeError) else "archive cannot be safely read"
        # Do not print raw JSON, paths, or names supplied by archives.
        if isinstance(exc, json.JSONDecodeError) or reason == "ambiguous JSON: repeated key":
            reason = "audit manifest is not an unambiguous JSON object"
        print("Evidence not verified: " + reason, file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
