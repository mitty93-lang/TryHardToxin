"""Detect settings and build-data drift within a verified, saved audit-only ZIP."""
# SPDX-License-Identifier: MIT
import argparse
import json
from pathlib import Path
import zipfile
import zlib

from check_hardening import HEX, read_object
from verify_evidence_bundle import load_single_audit_snapshots


def compare(before, after):
    if not all(isinstance(x, dict) for x in (before, after)):
        raise ValueError("expected both snapshot objects")
    report = {}
    for section in ("settings", "properties"):
        a, b = before.get(section), after.get(section)
        if (not isinstance(a, dict) or not isinstance(b, dict) or not a or not b
                or any(v is not None and not isinstance(v, str)
                       for obj in (a,b) for v in obj.values())):
            raise ValueError("incomplete or invalid observable data")
        left, right = set(a), set(b)
        report[section] = {"compared":len(left & right),"added":len(right-left),
                           "removed":len(left-right),
                           "changed":sum(a[k] != b[k] for k in left & right)}
    return {"groups":report,"stable":not any(r[k] for r in report.values()
                                            for k in ("added","removed","changed")),
            "source":"saved_archived_audit_only","production_qualified":False}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip",type=Path)
    p.add_argument("--sha256",required=True)
    a=p.parse_args()
    try:
        if not HEX.fullmatch(a.sha256):
            raise ValueError("trusted SHA-256 required")
        states=load_single_audit_snapshots(a.zip,a.sha256,compare=True)
        r=compare(*(read_object(states[n]) for n in ("before.json","after.json")))
    except (OSError,ValueError,KeyError,RuntimeError,EOFError,zipfile.BadZipFile,zlib.error,RecursionError):
        p.exit(2,"Stability check rejected: verify the trusted checksum and audit snapshot format.\n")
    print(json.dumps(r,indent=2))
    raise SystemExit(not r["stable"])
