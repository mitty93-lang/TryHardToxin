#!/usr/bin/env python3
"""Check the exact hashes of declared, portable regular source files."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import stat
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "SOURCE-SHA256.json"
MAX_MANIFEST = 1024 * 1024
MAX_FILE = 16 * 1024 * 1024
MAX_TOTAL = 128 * 1024 * 1024
MAX_ENTRIES = 2048
HEX = re.compile(r"[0-9a-f]{64}")
SEGMENT = re.compile(r"[A-Za-z0-9_.-]{1,120}")
DEVICE = re.compile(r"(?:NUL|CON|PRN|AUX|COM[1-9]|LPT[1-9])(?:\.|$)", re.I)
CHUNK = 64 * 1024


def no_duplicates(pairs):
    data = {}
    for key, val in pairs:
        if key in data:
            raise ValueError("duplicate manifest key")
        data[key] = val
    return data


def parse(raw):
    def invalid(_):
        raise ValueError("manifest contains a non-finite token")

    manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates, parse_constant=invalid)
    if not isinstance(manifest, dict) or not 1 <= len(manifest) <= MAX_ENTRIES:
        raise ValueError("manifest has unsupported entry count")
    folded = set()
    for path, sha in manifest.items():
        names = path.split("/")
        normalized = path.casefold()
        if (len(names) > 32 or normalized == MANIFEST.casefold() or normalized in folded
                or any(not SEGMENT.fullmatch(n) or n.endswith(".") or DEVICE.match(n) for n in names)
                or not isinstance(sha, str) or not HEX.fullmatch(sha)):
            raise ValueError("manifest contains an invalid path, alias or digest")
        folded.add(normalized)
    for path in folded:
        parent = path.rpartition("/")[0]
        while parent:
            if parent in folded:
                raise ValueError("source file aliases a directory")
            parent = parent.rpartition("/")[0]
    return manifest


def open_regular(root, name):
    node = root
    for part in name.split("/"):
        node = node / part
        attrs = node.lstat()
        if stat.S_ISLNK(attrs.st_mode) or (getattr(attrs, "st_file_attributes", 0) &
                                          getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
            raise ValueError("linked source path")
    if not stat.S_ISREG(attrs.st_mode) or not node.resolve().is_relative_to(root):
        raise ValueError("source member is not a confined regular file")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    handle = os.fdopen(os.open(node, flags), "rb")
    info = os.fstat(handle.fileno())
    if not stat.S_ISREG(info.st_mode) or (info.st_dev, info.st_ino) != (attrs.st_dev, attrs.st_ino):
        handle.close()
        raise ValueError("source member changed before reading")
    return handle, info


def measure(root, path, limit, capture=False):
    f, start = open_regular(root, path)
    total = 0
    result = bytearray() if capture else hashlib.sha256()
    with f:
        if start.st_size > limit:
            raise ValueError("source size limit exceeded")
        while chunk := f.read(min(CHUNK, limit - total + 1)):
            total += len(chunk)
            if total > limit:
                raise ValueError("source size limit exceeded")
            (result.extend if capture else result.update)(chunk)
        end = os.fstat(f.fileno())
        if total != start.st_size or (start.st_size, start.st_mtime_ns) != (end.st_size, end.st_mtime_ns):
            raise ValueError("source changed while reading")
    return total, bytes(result) if capture else result.hexdigest()


def undeclared(root, manifest):
    allowed_dirs=set()
    for rel in manifest:
        parent=rel.rpartition("/")[0]
        while parent:
            allowed_dirs.add(parent)
            parent=parent.rpartition("/")[0]
    pending=[(root,"")]
    extra=[]
    visited=0
    while pending:
        path,prefix=pending.pop()
        with os.scandir(path) as entries:
            for item in entries:
                visited+=1
                if visited>MAX_ENTRIES*8:
                    raise ValueError("strict tree scan exceeded entry limit")
                name=prefix+item.name
                props=item.stat(follow_symlinks=False)
                linked=stat.S_ISLNK(props.st_mode) or bool(getattr(props,"st_file_attributes",0) &
                           getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0))
                if not linked and stat.S_ISDIR(props.st_mode) and name in allowed_dirs:
                    pending.append((Path(item.path),name+"/"))
                elif not linked and stat.S_ISREG(props.st_mode) and name in manifest:
                    continue
                else:
                    extra.append(name)
    return sorted(extra)


def inspect(root, manifest_sha256=None, *, strict_tree=False):
    root = Path(root).resolve()
    _, raw = measure(root, MANIFEST, MAX_MANIFEST, capture=True)
    digest = hashlib.sha256(raw).hexdigest()
    if manifest_sha256 is not None and (not HEX.fullmatch(manifest_sha256) or
                                        not hmac.compare_digest(digest, manifest_sha256)):
        raise ValueError("manifest differs from expected SHA-256")
    declared = parse(raw)
    failures = []
    categories = {"missing": 0, "unreadable_or_outside_limits": 0, "digest_mismatch": 0}
    remaining = MAX_TOTAL
    for name, expected in sorted(declared.items()):
        issue = None
        try:
            n, got = measure(root, name, min(remaining, MAX_FILE))
            remaining -= n
            if not hmac.compare_digest(got, expected):
                issue = "digest_mismatch"
        except FileNotFoundError:
            issue = "missing"
        except (OSError, ValueError, RuntimeError):
            issue = "unreadable_or_outside_limits"
        if issue:
            categories[issue] += 1
            failures.append({"path": name, "result": issue})
    extra = undeclared(root, {*declared, MANIFEST}) if strict_tree else []
    return {"schema": 1, "manifest_sha256": digest, "manifest_anchored": manifest_sha256 is not None,
            "declared_files": len(declared), "verified_files": len(declared)-len(failures),
            "counts": categories, "failures": failures,
            **({"undeclared_paths": extra} if strict_tree else {}),
            "outcome": "verified" if not failures and not extra else "review"}


def verify(root):
    result = inspect(root)
    return result["declared_files"], [row["path"] for row in result["failures"]]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="target source-only folder")
    parser.add_argument("--manifest-sha256", help="independently trusted digest of SOURCE-SHA256.json")
    parser.add_argument("--json", action="store_true", help="emit a portable verification report")
    parser.add_argument("--strict-tree", action="store_true", help="reject every undeclared path in a freshly extracted source tree")
    args = parser.parse_args(argv)
    try:
        result = inspect(args.root, args.manifest_sha256, strict_tree=args.strict_tree)
    except (OSError, ValueError, RuntimeError, RecursionError):
        print("Source integrity unavailable: check the manifest format, trust anchor, and path declarations.", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f'{result["verified_files"]}/{result["declared_files"]} declared source files verified')
        for failure in result["failures"]:
            print("Requires review:", failure["path"])
        for path in result.get("undeclared_paths", []):
            print("Undeclared path:", json.dumps(path, ensure_ascii=True))
    return 0 if result["outcome"] == "verified" else 2


if __name__ == "__main__":
    raise SystemExit(main())
