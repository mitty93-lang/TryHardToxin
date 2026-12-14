#!/usr/bin/env python3
"""Compare recorded Android WebView provider evidence with explicit local policy."""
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
    from .verify_evidence_bundle import load_single_audit_snapshots
else:
    from check_hardening import HEX, load_bytes, read_object
    from verify_evidence_bundle import load_single_audit_snapshots

PKG = r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+"
NAME = re.compile(PKG)
CURRENT = re.compile(rf"Current WebView package \(name, version\): \(({PKG}), ([^,()\r\n]{{1,128}})\)")
VALID = re.compile(rf"Valid package ({PKG}) \(versionName: ([^,()\r\n]{{1,128}}), versionCode: ([0-9]{{1,19}})(?:, [^()\r\n]+)?\).*")
INVENTORY = re.compile(rf"package:({PKG}|android)[ \t]+versionCode:([0-9]{{1,19}})(?:[ \t]+.*)?")
COUNT = re.compile(r"[0-9]{1,4}")
MAX_VERSION = (1 << 63) - 1
CAPTURE_LIMIT = 500000
STATES = ("matches", "not_matching", "unverified", "conflicting")


def version_code(value):
    if not re.fullmatch(r"[0-9]{1,19}",value) or not 1<=int(value)<=MAX_VERSION:
        raise ValueError("version floor must be a positive Android version code")
    return int(value)


def expected_policy(values):
    result={}
    for row in values:
        name, sep, floor=row.partition("=")
        if not sep or not NAME.fullmatch(name) or len(name)>255 or name in result:
            raise ValueError("use one distinct PACKAGE=MIN_VERSION_CODE per approved provider")
        result[name]=version_code(floor)
    if not result:
        raise ValueError("at least one approved provider and version floor is required")
    return result


def observation(snapshot, key):
    root=snapshot.get("observations")
    item=root.get(key) if isinstance(root,dict) else None
    if not isinstance(item,dict) or item.get("status")!="ok" or item.get("error")!="":
        return None
    output=item.get("output")
    if not isinstance(output,str) or len(output)>=CAPTURE_LIMIT:
        return None
    return [line.strip() for line in output.splitlines() if line.strip()]


def pull(lines,prefix):
    rows=[s[len(prefix):].strip() for s in lines if s.startswith(prefix)]
    return rows[0] if len(rows)==1 else None


def provider_version(lines,inv,name,version,floor):
    if inv is None:
        return "unverified","package_inventory_unavailable"
    candidates=[VALID.fullmatch(s) for s in lines if s.startswith(f"Valid package {name} (")]
    versions=[]
    for line in inv:
        match=INVENTORY.fullmatch(line)
        if match is None:
            return "unverified","invalid_inventory_row"
        if match[1]==name:
            versions.append(match[2])
    if len(candidates)>1 or len(versions)>1:
        return "conflicting","duplicate_active_provider_rows"
    if len(candidates)!=1 or not candidates[0] or len(versions)!=1:
        return "unverified","active_provider_version_not_corroborated"
    service=candidates[0]
    try:
        from_service=version_code(service[3])
        from_inventory=version_code(versions[0])
    except ValueError:
        return "unverified","invalid_reported_version"
    if service[2]!=version or from_service!=from_inventory:
        return "conflicting","active_provider_details_disagree"
    if floor is None:
        return "unverified","no_trusted_floor_for_reported_provider"
    return ("matches","reported_provider_version_meets_floor") if from_service>=floor else ("not_matching","reported_provider_version_below_floor")


def readiness(lines):
    dirty=pull(lines,"WebView package dirty:")
    found=pull(lines,"Any WebView package installed:")
    start=pull(lines,"Number of relros started:")
    finish=pull(lines,"Number of relros finished:")
    if found=="false" or dirty=="true":
        return "not_matching","service_reports_missing_or_pending_provider"
    if found!="true" or dirty!="false" or start is None or finish is None or not COUNT.fullmatch(start) or not COUNT.fullmatch(finish):
        return "unverified","incomplete_service_preparation_record"
    a,b=int(start),int(finish)
    if b>a:
        return "conflicting","service_preparation_counts_disagree"
    if a==0:
        return "unverified","no_preparation_observed"
    return ("matches","reported_service_preparation_finished") if a==b else ("not_matching","reported_service_preparation_pending")


def review(snapshot,policy):
    lines=observation(snapshot,"webview")
    e_provider=e_version=e_ready=("unverified","webview_service_evidence_unavailable")
    if lines is not None:
        seen=[line for line in lines if line.startswith("Current WebView package")]
        m=CURRENT.fullmatch(seen[0]) if len(seen)==1 else None
        if len(seen)>1:
            e_provider=e_version=e_ready=("conflicting","duplicate_current_provider")
        elif m:
            name,ver=m.groups()
            e_provider=("matches","reported_provider_is_approved") if name in policy else ("not_matching","reported_provider_not_approved")
            e_version=provider_version(lines,observation(snapshot,"all_packages"),name,ver,policy.get(name))
            e_ready=readiness(lines)
        elif seen and seen[0]=="Current WebView package is null":
            e_provider=("not_matching","service_reports_no_active_provider")
    controls=[dict(control=key,status=x[0],reason=x[1])
              for key,x in (("active_provider",e_provider),("provider_version",e_version),("service_preparation",e_ready))]
    counts={s:sum(c["status"]==s for c in controls) for s in STATES}
    return {"schema":1,"scope":"reported_android_webview_state","counts":counts,"controls":controls,
            "result":"matches_policy" if counts["matches"]==len(controls) else "review"}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report_dir",type=Path, help="completed audit folder or trusted single-audit ZIP")
    p.add_argument("--archive-sha256", help="independently trusted archived audit digest")
    p.add_argument("--allow-provider",action="append",required=True,metavar="PACKAGE=MIN_VERSION_CODE")
    a=p.parse_args(argv)
    try:
        policy=expected_policy(a.allow_provider)
        if a.archive_sha256 is not None:
            raw=load_single_audit_snapshots(a.report_dir,a.archive_sha256)["after.json"]
        else:
            m=read_object(load_bytes(a.report_dir/"manifest.sha256.json"))
            digest=m.get("after.json")
            if not isinstance(digest,str) or not HEX.fullmatch(digest):
                raise ValueError("manifest is missing a valid after.json digest")
            raw=load_bytes(a.report_dir/"after.json")
            if hashlib.sha256(raw).hexdigest()!=digest:
                raise ValueError("after.json does not match the local manifest")
        result=review(read_object(raw),policy)
    except (OSError,ValueError,RecursionError,KeyError,RuntimeError,EOFError,zipfile.BadZipFile,zlib.error,NotImplementedError):
        print("WebView review unavailable: a required input is invalid or does not match its trusted record.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 0 if result["result"]=="matches_policy" else 1


if __name__=="__main__":
    raise SystemExit(main())
