#!/usr/bin/env python3
"""Review Android installer-of-record evidence from a single local audit."""
# SPDX-License-Identifier: MIT
# TryHardToxin — Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile
import zlib

if __package__:
    from .check_hardening import HEX, load_bytes, read_object
else:
    from check_hardening import HEX, load_bytes, read_object

PACKAGE = r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+"
PACKAGE_NAME = re.compile(PACKAGE)
ROW = re.compile(rf"package:({PACKAGE})[ \t]+installer=(null|{PACKAGE})")
COLLECTOR_TEXT_LIMIT = 500000
STATUSES = ("approved_installer", "installer_not_approved", "installer_unverified")


def inventory(snapshot):
    observations = snapshot.get("observations")
    ob = observations.get("packages") if isinstance(observations,dict) else None
    if not isinstance(ob,dict) or ob.get("status") != "ok":
        raise ValueError("third-party package listing did not complete")
    data = ob.get("output")
    # The existing collector clips observed text at this exact character count.
    # Never call a possibly truncated inventory complete.
    if not isinstance(data,str) or len(data)>=COLLECTOR_TEXT_LIMIT or ob.get("error") != "":
        raise ValueError("package listing is unavailable, possibly truncated, or accompanied by errors")
    rows = {}
    for n,line in enumerate(data.splitlines(),1):
        if not line.strip():
            continue
        m = ROW.fullmatch(line.strip())
        if m is None or len(m[1])>255 or len(m[2])>255:
            raise ValueError(f"package listing contains an invalid row at line {n}")
        pkg, installer = m.groups()
        if pkg in rows:
            raise ValueError(f"package listing contains a duplicate at line {n}")
        rows[pkg] = None if installer == "null" else installer
    return rows


def review(rows, allowed, use_names=False):
    if not allowed or any(not PACKAGE_NAME.fullmatch(x) or len(x)>255 for x in allowed):
        raise ValueError("give one or more approved installer package IDs")
    counts = dict.fromkeys(STATUSES,0)
    output = {"schema":1,"scope":"third_party_apps_reported_by_audit","counts":counts}
    if use_names:
        output["packages"]=[]
    for pkg, inst in sorted(rows.items()):
        status = ("installer_unverified" if inst is None else
                  "approved_installer" if inst in allowed else "installer_not_approved")
        counts[status]+=1
        if use_names:
            output["packages"].append(dict(package=pkg,installer_of_record=inst,status=status))
    output["result"] = ("no_apps_reported" if not rows else
                        "matches_policy" if counts["approved_installer"]==len(rows) else "review")
    return output


def archive_review(path, sha, allowed):
    if __package__:
        from .verify_evidence_bundle import load_single_audit_snapshots
    else:
        from verify_evidence_bundle import load_single_audit_snapshots
    data = load_single_audit_snapshots(path, sha)["after.json"]
    return review(inventory(read_object(data)), allowed, False)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report_dir",type=Path,help="one completed audit folder or one independently verified audit ZIP")
    p.add_argument("--archive-sha256",help="independently trusted audit ZIP digest; ZIP mode is count-only")
    p.add_argument("--allow-installer",action="append",required=True,metavar="PACKAGE",
                   help="locally approved exact installer package ID; repeat for additional installers")
    p.add_argument("--include-app-names",action="store_true",
                   help="include private app and installer names in local results")
    a=p.parse_args(argv)
    try:
        if a.archive_sha256 is not None:
            if a.include_app_names:
                raise ValueError("archive mode is count-only; app names are not emitted")
            result=archive_review(a.report_dir,a.archive_sha256,set(a.allow_installer))
        else:
            manifest=read_object(load_bytes(a.report_dir/"manifest.sha256.json"))
            digest=manifest.get("after.json")
            if not isinstance(digest,str) or not HEX.fullmatch(digest):
                raise ValueError("manifest is missing a valid after.json digest")
            data=load_bytes(a.report_dir/"after.json")
            if hashlib.sha256(data).hexdigest()!=digest:
                raise ValueError("after.json does not match the local manifest")
            result=review(inventory(read_object(data)),set(a.allow_installer),a.include_app_names)
    except (OSError, ValueError, RecursionError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error, NotImplementedError) as exc:
        print("Installer review unavailable:",str(exc) if a.archive_sha256 is None else "verify the trusted archive and use counts-only output.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 1 if result["result"]=="review" else 0


if __name__=="__main__":
    raise SystemExit(main())
