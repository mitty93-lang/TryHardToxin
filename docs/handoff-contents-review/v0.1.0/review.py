"""Compare an offline handoff ZIP with a trusted inventory of its member bytes."""
# SPDX-License-Identifier: MIT
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import zipfile

NAME = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*")
SHA = re.compile(r"[0-9a-f]{64}")
LIMIT = 16 * 1024 * 1024


def key(name):
    if not isinstance(name, str) or not NAME.fullmatch(name) or any(
            part in (".", "..") for part in name.split("/")):
        raise ValueError("invalid archive member path")
    return name.casefold()


def review(path, expected):
    if not isinstance(expected, dict) or not 1 <= len(expected) <= 128:
        raise ValueError("invalid trusted inventory")
    keys = set()
    for name, digest in expected.items():
        folded = key(name)
        if folded in keys or not isinstance(digest, str) or not SHA.fullmatch(digest):
            raise ValueError("ambiguous name or invalid digest")
        keys.add(folded)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError("not a regular bounded ZIP")
    observed, names = {}, set()
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        if len(entries) > 128 or sum(e.file_size for e in entries) > LIMIT:
            raise ValueError("archive exceeds review limits")
        for e in entries:
            folded = key(e.filename)
            mode = stat.S_IFMT(e.external_attr >> 16)
            if folded in names or e.is_dir() or mode not in (0, stat.S_IFREG) or e.flag_bits & 1 or e.compress_type not in (0,8):
                raise ValueError("unsupported or ambiguous ZIP entry")
            names.add(folded)
            with z.open(e) as f:
                data = f.read(LIMIT+1)
            if len(data) != e.file_size:
                raise ValueError("archive member size differs")
            observed[e.filename] = hashlib.sha256(data).hexdigest()
    return {"added": sorted(observed.keys()-expected.keys()),
            "missing": sorted(expected.keys()-observed.keys()),
            "changed": sorted(n for n in observed.keys() & expected.keys() if observed[n]!=expected[n]),
            "checked_members": len(observed)}


def unique(rows):
    result=dict(rows)
    if len(result)!=len(rows):
        raise ValueError("duplicate inventory key")
    return result


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip",type=Path)
    p.add_argument("inventory",type=Path)
    a=p.parse_args()
    try:
        with a.inventory.open("rb") as f:
            raw=f.read(65537)
        if len(raw)>65536:
            raise ValueError("inventory exceeds size limit")
        result=review(a.zip,json.loads(raw,object_pairs_hook=unique))
    except (OSError,ValueError,RuntimeError,zipfile.BadZipFile,RecursionError) as exc:
        p.exit(2,f"Review rejected: {exc}\n")
    print(json.dumps(result,indent=2))
    raise SystemExit(bool(result["added"] or result["missing"] or result["changed"]))
