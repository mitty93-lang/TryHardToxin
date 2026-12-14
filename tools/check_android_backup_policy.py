#!/usr/bin/env python3
"""Check the Android backup and device transfer exclusions in the offline source."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from check_manifest_resource_links import children, xml

NS = "{http://schemas.android.com/apk/res/android}"
DOMAINS = set("root file database sharedpref external device_root device_file device_database device_sharedpref".split())
LEGACY = "backup_rules_legacy"
MODERN = "backup_rules"


def complete(section):
    rows = list(section)
    return len(rows) == len(DOMAINS) and all(
        r.tag == "exclude" and not list(r) and set(r.attrib) == {"domain", "path"}
        and r.get("path") == "." for r in rows) and {r.get("domain") for r in rows} == DOMAINS


def inspect(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("not an ordinary Android main source root")
    apps = xml(root/"AndroidManifest.xml", "manifest").findall("application")
    if len(apps) != 1:
        raise ValueError("expected exactly one application")
    app = apps[0]
    ref = (app.get(NS+"allowBackup"), app.get(NS+"fullBackupContent"), app.get(NS+"dataExtractionRules"))
    if ref != ("false", "@xml/"+LEGACY, "@xml/"+MODERN):
        raise ValueError("application is not bound to both backup policy resources")
    for directory in children(root/"res"):
        if directory.name.startswith("xml-") and directory.is_dir():
            if any((directory/(name+".xml")).exists() for name in (LEGACY, MODERN)):
                raise ValueError("unexpected policy override in qualified resources")
    target = root/"res"/"xml"
    children(target)
    legacy = xml(target/(LEGACY+".xml"), "full-backup-content")
    modern = xml(target/(MODERN+".xml"), "data-extraction-rules")
    if [s.tag for s in modern] != ["cloud-backup", "device-transfer"]:
        raise ValueError("expected one cloud backup and one device transfer section")
    if not all(complete(section) for section in (legacy, *modern)):
        raise ValueError("one or more domains lack exact root exclusions")
    return {"allow_backup":False, "legacy_excluded_domains":len(DOMAINS),
            "cloud_excluded_domains":len(DOMAINS), "device_transfer_excluded_domains":len(DOMAINS),
            "scope":"main_source_xml", "runtime_transfer_verified":False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("android_main",type=Path)
    a=p.parse_args()
    try:
        report=inspect(a.android_main)
    except (ValueError,OSError,ET.ParseError) as exc:
        p.exit(2,f"Backup policy check failed: {exc}\n")
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
