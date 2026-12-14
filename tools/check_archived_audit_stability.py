"""Detect settings and build-data drift within a verified, saved audit-only ZIP."""
# SPDX-License-Identifier: MIT
import argparse
import json
from pathlib import Path
import zipfile
import zlib

from check_hardening import HEX, read_object
from verify_evidence_bundle import load_single_audit_snapshots


def compare(before, after, require_observed=False, required=None):
    if not all(isinstance(x, dict) for x in (before, after)):
        raise ValueError("expected both snapshot objects")
    report, absent = {}, {}
    required = required or {"settings": [], "properties": []}
    for section in ("settings", "properties"):
        a, b = before.get(section), after.get(section)
        if (not isinstance(a, dict) or not isinstance(b, dict) or not a or not b
                or any(v is not None and not isinstance(v, str)
                       for obj in (a,b) for v in obj.values())):
            raise ValueError("incomplete or invalid observable data")
        left, right = set(a), set(b)
        absent[section] = sum(a.get(k) is None or b.get(k) is None for k in left | right | set(required[section]))
        report[section] = {"compared":len(left & right),"added":len(right-left),
                           "removed":len(left-right),
                           "changed":sum(a[k] != b[k] for k in left & right)}
    result = {"groups":report,"stable":not any(r[k] for r in report.values()
                                              for k in ("added","removed","changed")),
              "source":"saved_archived_audit_only","production_qualified":False}
    if require_observed or any(required.values()):
        result["unobserved_either_side"] = absent
        result["coverage_complete"] = not any(absent.values())
        result["strict_pass"] = result["stable"] and result["coverage_complete"]
    return result


def parse_required(data):
    result = read_object(data)
    if set(result) != {"settings", "properties"} or not any(result.values()):
        raise ValueError("invalid observation requirement")
    for names in result.values():
        if (not isinstance(names, list) or len(names) > 128 or
                any(not isinstance(n, str) or not 1 <= len(n) <= 128 or not n.isascii() for n in names) or
                len(names) != len(set(names))):
            raise ValueError("invalid observation names")
    return result


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip",type=Path)
    p.add_argument("--sha256",required=True)
    p.add_argument("--require-observed", action="store_true",
                   help="reject a stable comparison if a field was null or absent on either side")
    p.add_argument("--required-observations",type=Path,help="trusted list of fields required on both sides")
    a=p.parse_args()
    try:
        if not HEX.fullmatch(a.sha256):
            raise ValueError("trusted SHA-256 required")
        required=None
        if a.required_observations is not None:
            with a.required_observations.open("rb") as src:
                data=src.read(16385)
            if len(data)>16384:
                raise ValueError("observation requirement exceeds size limit")
            required=parse_required(data)
        states=load_single_audit_snapshots(a.zip,a.sha256,compare=True)
        r=compare(*(read_object(states[n]) for n in ("before.json","after.json")),
                  require_observed=a.require_observed, required=required)
    except (OSError,ValueError,KeyError,RuntimeError,EOFError,zipfile.BadZipFile,zlib.error,RecursionError):
        p.exit(2,"Stability check rejected: verify the trusted checksum and audit snapshot format.\n")
    print(json.dumps(r,indent=2))
    raise SystemExit(not r.get("strict_pass",r["stable"]))
