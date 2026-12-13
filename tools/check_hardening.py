#!/usr/bin/env python3
"""Check TryHardToxin audit exports against Android hardening postconditions."""
# SPDX-License-Identifier: MIT
# TryHardToxin — Synthicsoft Labs LLC and contributors.
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys

MAX_BYTES = 16 * 1024 * 1024
HEX = re.compile(r"[0-9a-f]{64}")
DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
RULES = (
    ("application_verification", "package_verifier_enable", "1"),
    ("adb_install_verification", "verifier_verify_adb_installs", "1"),
    ("automatic_update_not_disabled", "ota_disable_automatic_update", "0"),
    ("wireless_debugging_disabled", "adb_wifi_enabled", "0"),
)
BUILD = (
    ("verified_boot_green", "ro.boot.verifiedbootstate", "green", frozenset(("green", "yellow", "orange", "red"))),
    ("bootloader_locked", "ro.boot.vbmeta.device_state", "locked", frozenset(("locked", "unlocked"))),
    ("production_build", "ro.build.type", "user", frozenset(("user", "userdebug", "eng"))),
    ("debuggable_off", "ro.debuggable", "0", frozenset(("0", "1"))),
    ("storage_reports_encrypted", "ro.crypto.state", "encrypted", frozenset(("encrypted", "unencrypted"))),
)


def load_bytes(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path.name}: expected a regular file")
    with path.open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"{path.name}: exceeds maximum size")
    return data


def reject_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("ambiguous JSON: repeated key")
        out[key] = value
    return out


def read_object(blob):
    ob = json.loads(blob, object_pairs_hook=reject_duplicates,
                    parse_constant=lambda _: (_ for _ in ()).throw(ValueError("malformed JSON number")))
    if not isinstance(ob, dict):
        raise ValueError("expected a JSON object")
    return ob


def observed(snapshot, group):
    section = snapshot.get(group)
    return section if isinstance(section, dict) else {}


def reported_day(value):
    try:
        return date.fromisoformat(value) if isinstance(value, str) and DAY.fullmatch(value) else None
    except ValueError:
        return None


def relation(value, wanted, known):
    if not isinstance(value, str) or value not in known:
        return "unverified"
    return "matches" if value == wanted else "not_matching"


def evaluate(snapshot, include_trust=False, patch_floor=None):
    settings = observed(snapshot, "settings")
    props = observed(snapshot, "properties")
    details = []
    for control, name, wanted in RULES:
        details.append({"control":control,"group":"device_setting",
                        "status":relation(settings.get(f"global:{name}"), wanted, ("0","1"))})
    if include_trust:
        for control,key,want,known in BUILD:
            details.append({"control":control,"group":"reported_platform",
                            "status":relation(props.get(key),want,known)})
        selinux = observed(snapshot, "observations").get("selinux")
        output = selinux.get("output") if isinstance(selinux,dict) and selinux.get("status")=="ok" else None
        details.append({"control":"selinux_enforcing","group":"reported_platform",
                        "status":relation(output,"Enforcing",("Enforcing","Permissive","Disabled"))})
    if patch_floor is not None:
        patch = reported_day(props.get("ro.build.version.security_patch"))
        state = "unverified" if patch is None else "matches" if patch >= patch_floor else "not_matching"
        details.append({"control":"framework_patch_floor","group":"reported_platform","status":state})
    counts={s:sum(row["status"]==s for row in details) for s in ("matches","not_matching","unverified")}
    return {"schema":1,"outcome":"matches" if counts["matches"]==len(details) else "review",
            "counts":counts,"controls":details}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report_dir",type=Path,help="one completed audit or maintenance folder")
    p.add_argument("--include-trust",action="store_true",help="require six explicit reported platform values")
    p.add_argument("--min-framework-patch",metavar="YYYY-MM-DD",
                   help="explicit operator-supplied framework patch floor")
    a=p.parse_args(argv)
    floor = reported_day(a.min_framework_patch)
    if a.min_framework_patch is not None and floor is None:
        p.error("--min-framework-patch must be a valid YYYY-MM-DD date")
    try:
        manifest=read_object(load_bytes(a.report_dir/"manifest.sha256.json"))
        digest=manifest.get("after.json")
        if not isinstance(digest,str) or not HEX.fullmatch(digest):
            raise ValueError("manifest is missing a valid after.json digest")
        data=load_bytes(a.report_dir/"after.json")
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError("after.json does not match the local manifest")
        result=evaluate(read_object(data),a.include_trust,floor)
    except (OSError,ValueError,RecursionError) as exc:
        print("Hardening verification unavailable:",exc,file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 0 if result["outcome"]=="matches" else 1


if __name__=="__main__":
    raise SystemExit(main())
