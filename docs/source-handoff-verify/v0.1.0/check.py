"""Verify an offline document or source handoff against a trusted checksum list."""
# SPDX-License-Identifier: MIT
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re

ROW = re.compile(r'([0-9a-f]{64})  ([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*)')


def check(root, records):
    root = root.resolve(strict=True)
    seen, output = set(), []
    for row in records.splitlines():
        hit = ROW.fullmatch(row)
        if not hit or len(output) >= 512:
            raise ValueError("malformed or oversized checksum list")
        expected, rel = hit.groups()
        pieces = rel.split("/")
        if rel.casefold() in seen or any(x in (".", "..") for x in pieces):
            raise ValueError("unsafe or duplicate path")
        seen.add(rel.casefold())
        path = root
        for part in pieces:
            path = path / part
            if path.is_symlink():
                raise ValueError("linked handoff member")
        state = "missing"
        if path.is_file():
            h = hashlib.sha256()
            remaining = 128 * 1024 * 1024
            with path.open("rb") as stream:
                while block := stream.read(65536):
                    remaining -= len(block)
                    if remaining < 0:
                        raise ValueError("handoff member exceeds limit")
                    h.update(block)
            state = "verified" if hmac.compare_digest(h.hexdigest(), expected) else "changed"
        output.append({"path": rel, "state": state})
    if not output:
        raise ValueError("checksum list is empty")
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("checksums",type=Path)
    a=p.parse_args()
    try:
        with a.checksums.open("rb") as f:
            raw=f.read(131073)
        if len(raw)>131072:
            raise ValueError("checksum list exceeds limit")
        rows=check(a.root,raw.decode("ascii"))
    except (OSError,ValueError) as exc:
        p.exit(2,f"Handoff verification rejected: {exc}\n")
    print(json.dumps(rows,indent=2))
    raise SystemExit(any(i["state"]!="verified" for i in rows))
