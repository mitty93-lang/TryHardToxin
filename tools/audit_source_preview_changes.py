#!/usr/bin/env python3
"""Verify two inert source-preview ZIPs and check their exact reviewed path changes."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import io
import json
from pathlib import Path
import stat
import sys
import zipfile
import zlib

from build_source_preview import MANIFEST, MAX_FILE, MAX_TOTAL, MAX_ENTRIES, namesafe
from check_hardening import HEX, read_object
from review_qualification_run_binding import metadata

KINDS = ("added", "removed", "modified")
MAX_ARCHIVE = 64 * 1024 * 1024
MAX_MANIFEST = 1024 * 1024


def archive_path(path, expected):
    if not HEX.fullmatch(expected) or path.is_symlink() or not path.is_file():
        raise ValueError("expected a trusted SHA-256 and an ordinary archive")
    with path.open("rb") as f:
        raw = f.read(MAX_ARCHIVE + 1)
    if len(raw) > MAX_ARCHIVE or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), expected):
        raise ValueError("archive size or trusted hash differs")
    return raw


def safe_index(archive):
    seen = set()
    index = {}
    rows = archive.infolist()
    if not 2 <= len(rows) <= MAX_ENTRIES + 1:
        raise ValueError("unexpected number of files")
    total = 0
    for row in rows:
        name = row.filename
        total += row.file_size
        limit = MAX_MANIFEST if name == MANIFEST else MAX_FILE
        if (name != row.orig_filename or not namesafe(name) or name.casefold() in seen or row.is_dir() or row.file_size > limit
                or total > MAX_TOTAL + MAX_MANIFEST or row.flag_bits & 1
                or stat.S_IFMT(row.external_attr >> 16) not in (0, stat.S_IFREG)):
            raise ValueError("unsafe or duplicate ZIP member")
        seen.add(name.casefold())
        index[name] = row
    for name in seen:
        parent = name.rpartition("/")[0]
        while parent:
            if parent in seen:
                raise ValueError("file aliases a member's parent directory")
            parent = parent.rpartition("/")[0]
    return index


def check_archive(data):
    with zipfile.ZipFile(io.BytesIO(data)) as arc:
        index = safe_index(arc)
        if MANIFEST not in index:
            raise ValueError("missing source manifest")
        with arc.open(index.pop(MANIFEST)) as entry:
            raw = entry.read(MAX_MANIFEST + 1)
        if len(raw) > MAX_MANIFEST:
            raise ValueError("manifest too large")
        manifest = read_object(raw)
        if set(manifest) != set(index):
            raise ValueError("ZIP members differ from declared source manifest")
        for name, expected in manifest.items():
            if not isinstance(expected, str) or not HEX.fullmatch(expected):
                raise ValueError("invalid declared source digest")
            size, digest = 0, hashlib.sha256()
            with arc.open(index[name]) as entry:
                while block := entry.read(65536):
                    size += len(block)
                    if size > MAX_FILE:
                        raise ValueError("member exceeds size cap")
                    digest.update(block)
            if size != index[name].file_size or not hmac.compare_digest(digest.hexdigest(), expected):
                raise ValueError("source member does not match declared digest")
    return manifest


def approve(doc, archive_hashes=None):
    schema=doc.get("schema")
    if type(schema) is not int or schema not in (1,2):
        raise ValueError("expected approved change-list schema 1 or 2")
    keys={"schema",*KINDS}
    if schema==2:
        keys.update(("base_sha256","candidate_sha256"))
    if set(doc)!=keys:
        raise ValueError("unexpected approval fields")
    if schema==2:
        anchors=(doc["base_sha256"],doc["candidate_sha256"])
        if (archive_hashes is None or any(not isinstance(n,str) or not HEX.fullmatch(n) for n in anchors)
                or not all(hmac.compare_digest(x,y) for x,y in zip(anchors,archive_hashes,strict=True))):
            raise ValueError("approval does not bind this exact ordered archive pair")

    seen = set()
    approval = {}
    for kind in KINDS:
        files = doc[kind]
        if not isinstance(files, list) or len(files) > MAX_ENTRIES:
            raise ValueError("invalid approved path list")
        approval[kind] = set()
        for name in files:
            if (not isinstance(name, str) or not namesafe(name) or name.casefold() in seen
                    or name.casefold() == MANIFEST.casefold()):
                raise ValueError("unsafe path, repeated approval or manifest self-reference")
            seen.add(name.casefold())
            approval[kind].add(name)
    return approval


def compare(base, candidate, decision, *, archive_hashes=None):
    old, new = base.keys(), candidate.keys()
    observed = {"added": new - old, "removed": old - new,
                "modified": {n for n in old & new if base[n] != candidate[n]}}
    approved = approve(decision, archive_hashes)
    unexpected = {k: sorted(observed[k] - approved[k]) for k in KINDS}
    not_seen = {k: sorted(approved[k] - observed[k]) for k in KINDS}
    return {"schema": 1, "scope": "source_preview_manifest_byte_diff",
            "verified_source_counts": {"base": len(base), "candidate": len(candidate)},
            "observed": {k: sorted(observed[k]) for k in KINDS},
            "unexpected": unexpected, "approved_but_unseen": not_seen,
            "outcome": "matches_approved" if observed == approved else "review",
            "approval_archive_bound": decision["schema"]==2,
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", required=True, nargs=2, metavar=("ZIP", "SHA256"))
    p.add_argument("--candidate", required=True, nargs=2, metavar=("ZIP", "SHA256"))
    p.add_argument("--approved", required=True, type=Path)
    args = p.parse_args(argv)
    try:
        old = check_archive(archive_path(Path(args.base[0]), args.base[1]))
        new = check_archive(archive_path(Path(args.candidate[0]), args.candidate[1]))
        result = compare(old, new, metadata(args.approved), archive_hashes=(args.base[1],args.candidate[1]))
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile,
            zlib.error, NotImplementedError, RecursionError):
        print("Source comparison unavailable: check both archive proofs and the approved path list.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(result["outcome"] != "matches_approved")


if __name__ == "__main__":
    raise SystemExit(main())
