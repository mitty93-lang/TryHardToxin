#!/usr/bin/env python3
"""Create a reproducible TryHardToxin source preview from its exact SHA-256 manifest."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile
import zlib

from check_hardening import HEX, read_object

MANIFEST = "SOURCE-SHA256.json"
MAX_FILE = 16 * 1024 * 1024
MAX_TOTAL = 128 * 1024 * 1024
MAX_ENTRIES = 2048
SEGMENT = re.compile(r"[A-Za-z0-9_.-]{1,120}")
WINDOWS_DEVICES = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.I)


def namesafe(name):
    nodes = name.split("/")
    return bool(nodes and all(
        SEGMENT.fullmatch(s) and s not in (".", "..") and not s.endswith(".")
        and not WINDOWS_DEVICES.match(s) for s in nodes))


def read_regular(root, name):
    path = root
    for segment in name.split("/"):
        path = path / segment
        if path.is_symlink():
            raise ValueError("linked source entries are not permitted")
    if not path.is_file() or not path.resolve().is_relative_to(root):
        raise ValueError("missing or nonregular source entry")
    with path.open("rb") as stream:
        data = stream.read(MAX_FILE + 1)
    if len(data) > MAX_FILE:
        raise ValueError("source entry exceeds size limit")
    return data


def archive_bytes(root, *, stored=False):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("source root must be a real directory")
    root = root.resolve()
    raw = read_regular(root, MANIFEST)
    manifest = read_object(raw)
    if not 1 <= len(manifest) <= MAX_ENTRIES:
        raise ValueError("source count outside limits")
    folded = {MANIFEST.casefold()}
    for name, expected in manifest.items():
        if (not namesafe(name) or name.casefold() in folded
                or not isinstance(expected, str) or not HEX.fullmatch(expected)):
            raise ValueError("unsafe, ambiguous, or invalid manifest entry")
        folded.add(name.casefold())
    out = io.BytesIO()
    total = len(raw)
    method = zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(out, "w", compression=method, compresslevel=9) as archive:
        for name in sorted([*manifest, MANIFEST]):
            data = raw if name == MANIFEST else read_regular(root, name)
            if name != MANIFEST and hashlib.sha256(data).hexdigest() != manifest[name]:
                raise ValueError("declared source SHA-256 does not match")
            if name != MANIFEST:
                total += len(data)
            if total > MAX_TOTAL:
                raise ValueError("aggregate source size exceeds limit")
            item = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item, data, compress_type=method, compresslevel=9)
    return out.getvalue(), len(manifest)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_root", type=Path)
    p.add_argument("output_zip", type=Path)
    p.add_argument("--stored", action="store_true", help="write without a DEFLATE runtime dependency")
    a = p.parse_args(argv)
    if a.output_zip.suffix.lower() != ".zip":
        p.error("destination must have a .zip extension")
    created = False
    try:
        data, count = archive_bytes(a.source_root, stored=a.stored)
        with a.output_zip.open("xb") as stream:
            created = True
            stream.write(data)
    except (OSError, ValueError, RecursionError, RuntimeError, zlib.error):
        if created:
            try:
                a.output_zip.unlink()
            except OSError:
                print("Remove the incomplete output before retrying.", file=sys.stderr)
        print("Source preview not written: verify declared source hashes and use a new output ZIP.", file=sys.stderr)
        return 2
    print(json.dumps({"source_files": count, "archive_bytes": len(data),
                      "sha256": hashlib.sha256(data).hexdigest(),
                      "compression_runtime": None if a.stored else zlib.ZLIB_RUNTIME_VERSION,
                      "compression": "stored" if a.stored else "deflate"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
