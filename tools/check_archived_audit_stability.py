"""Detect settings and build-data drift within a verified, saved audit-only ZIP."""
# SPDX-License-Identifier: MIT
import argparse
import json
from pathlib import Path
import zipfile
import zlib

from check_hardening import HEX, read_object
from verify_evidence_bundle import load_single_audit_snapshots


def compare(before, after, require_observed=False):
    if not all(isinstance(x, dict) for x in (before, after)):
        raise ValueError("expected both snapshot objects")
    report, absent = {}, {}
    for section in ("settings", "properties"):
        a, b = before.get(section), after.get(section)
        if (not isinstance(a, dict) or not isinstance(b, dict) or not a or not b
                or any(v is not None and not isinstance(v, str)
                       for obj in (a,b) for v in obj.values())):
            raise ValueError("incomplete or invalid observable data")
        left, right = set(a), set(b)
        absent[section] = sum(a.get(k) is None or b.get(k) is None for k in left | right)
        report[section] = {"compared":len(left & right),"added":len(right-left),
                           "removed":len(left-right),
                           "changed":sum(a[k] != b[k] for k in left & right)}
    result = {"groups":report,"stable":not any(r[k] for r in report.values()
                                              for k in ("added","removed","changed")),
              "source":"saved_archived_audit_only","production_qualified":False}
    if require_observed:
        result["unobserved_either_side"] = absent
        result["coverage_complete"] = not any(absent.values())
        result["strict_pass"] = result["stable"] and result["coverage_complete"]
    return result


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip",type=Path)
    p.add_argument("--sha256",required=True)
    p.add_argument("--require-observed", action="store_true",
                   help="reject a stable comparison if a field was null or absent on either side")
    a=p.parse_args()
    try:
        if not HEX.fullmatch(a.sha256):
            raise ValueError("trusted SHA-256 required")
        states=load_single_audit_snapshots(a.zip,a.sha256,compare=True)
        r=compare(*(read_object(states[n]) for n in ("before.json","after.json")),
                  require_observed=a.require_observed)
    except (OSError,ValueError,KeyError,RuntimeError,EOFError,zipfile.BadZipFile,zlib.error,RecursionError):
        p.exit(2,"Stability check rejected: verify the trusted checksum and audit snapshot format.\n")
    print(json.dumps(r,indent=2))
    raise SystemExit(not r.get("strict_pass",r["stable"]))
