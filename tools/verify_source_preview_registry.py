#!/usr/bin/env python3
"""Verify versioned source-preview packages anchored to a trusted checkout manifest."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys
import zipfile
import zlib

from check_hardening import HEX, read_object
from source_integrity import MANIFEST, MAX_MANIFEST, measure, parse
from verify_source_preview_receipt import MAX_RECEIPT, PATH_RE, SEMVER, verify

FOLDER = re.compile(r"[a-z0-9][a-z0-9-]{0,90}")
RECEIPT = re.compile(r"source-previews/([a-z0-9][a-z0-9-]{0,90})/v([0-9.]{1,24})/receipt\.json")
MAX_PROJECTS = 384
MAX_PROJECT_ENTRIES = 128
MAX_TOTAL_RECORDS = 1024


def children(path, limit):
    if path.is_symlink() or not path.is_dir():
        raise ValueError("expected ordinary preview directory")
    found = []
    for item in path.iterdir():
        if len(found) >= limit:
            raise ValueError("registry directory exceeds limit")
        found.append(item)
    return sorted(found)


def discovered(root):
    receipts, archives = set(), set()
    for project in children(root/"source-previews", MAX_PROJECTS):
        if project.is_symlink() or not project.is_dir() or not FOLDER.fullmatch(project.name):
            raise ValueError("unexpected preview project")
        for entry in children(project, MAX_PROJECT_ENTRIES):
            if entry.is_symlink():
                raise ValueError("linked preview path")
            if entry.is_file() and entry.suffix == ".zip":
                archives.add(entry.relative_to(root).as_posix())
            if entry.is_dir() and entry.name.startswith("v") and SEMVER.fullmatch(entry.name[1:]):
                rec = entry/"receipt.json"
                if rec.exists() or rec.is_symlink():
                    if rec.is_symlink() or not rec.is_file():
                        raise ValueError("linked or invalid version receipt")
                    receipts.add(rec.relative_to(root).as_posix())
        if len(receipts) + len(archives) > MAX_TOTAL_RECORDS:
            raise ValueError("registry exceeds combined record limit")
    return receipts, archives


def inspect(root, wanted):
    if not HEX.fullmatch(wanted) or root.is_symlink() or not root.is_dir():
        raise ValueError("expected correct independent manifest hash and checkout")
    root = root.resolve()
    _, raw = measure(root, MANIFEST, MAX_MANIFEST, capture=True)
    if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), wanted):
        raise ValueError("checkout manifest differs from trusted digest")
    index = parse(raw)
    tracked = {f for f in index if RECEIPT.fullmatch(f)}
    on_disk, all_zips = discovered(root)
    issues = {"missing_tracked_receipts": sorted(tracked-on_disk),
              "untracked_receipts": sorted(on_disk-tracked), "invalid_receipts": [],
              "invalid_or_mismatched_packages": []}
    legacy, modern, bound_archives, modern_folders = [], {}, set(), set()
    for rel in sorted(tracked & on_disk):
        try:
            _, data = measure(root, rel, MAX_RECEIPT, capture=True)
            if not hmac.compare_digest(hashlib.sha256(data).hexdigest(), index[rel]):
                raise ValueError("receipt differs from anchored bytes")
            row = read_object(data)
        except (OSError, ValueError, RecursionError):
            issues["invalid_receipts"].append(rel)
            continue
        if "packaged_manifest_sha256" not in row:
            legacy.append(rel)
            continue
        slug, version = RECEIPT.fullmatch(rel).groups()
        modern_folders.add(slug)
        package, commit = row.get("source_zip"), row.get("artifact_commit")
        try:
            if (not isinstance(package, str) or not PATH_RE.fullmatch(package)
                    or not package.startswith("source-previews/"+slug+"/") or version != row.get("version")
                    or not isinstance(commit, str) or package not in all_zips or package in bound_archives):
                raise ValueError("receipt does not bind a unique versioned archive")
            bound_archives.add(package)
            result = verify(root/rel, index[rel], commit, root/Path(package).parent/"SHA256SUMS", root/package)
            modern[rel] = {"archive": package,"sha256": result["archive_sha256"],
                           "source_files_verified": result["source_files_verified"]}
        except (OSError, ValueError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile,
                zlib.error, NotImplementedError, RecursionError):
            issues["invalid_or_mismatched_packages"].append(rel)
    issues["unbound_archives_in_modern_projects"] = sorted(p for p in all_zips-bound_archives
                                                      if p.split("/")[1] in modern_folders)
    return {"schema": 1, "scope": "anchored_supported_source_preview_registry",
            "verified_modern_receipts": len(modern), "verified_modern_files": sum(x["source_files_verified"] for x in modern.values()),
            "total_discovered_archives": len(all_zips), "legacy_receipts": legacy,
            "archives_without_modern_binding": sorted(all_zips-bound_archives),
            "verified": modern,"issues": issues,
            "outcome": "supported_records_verified" if modern and not any(issues.values()) else "review",
            "production_qualified": False}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--expect-manifest-sha256", required=True)
    a=p.parse_args(argv)
    try:
        r=inspect(a.root,a.expect_manifest_sha256)
    except (OSError,ValueError,RuntimeError,RecursionError):
        print("Registry unavailable: supply a verified checkout and independently trusted manifest hash.",file=sys.stderr)
        return 2
    print(json.dumps(r,sort_keys=True,indent=2))
    return int(r["outcome"]=="review")


if __name__=="__main__":
    raise SystemExit(main())
