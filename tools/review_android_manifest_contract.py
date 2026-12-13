#!/usr/bin/env python3
"""Compare a local Android source manifest with reviewed permission and component declarations."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

from check_hardening import read_object

LIMIT = 128 * 1024
NS = "{http://schemas.android.com/apk/res/android}"
KIND = {"activity", "activity-alias", "service", "receiver", "provider"}
EXPECTED_FIELDS = {"app", "permissions", "components"}
APPLICATION = ("allowBackup", "usesCleartextTraffic", "debuggable", "permission",
               "networkSecurityConfig", "fullBackupContent", "dataExtractionRules")
COMPONENT = ("exported", "permission", "readPermission", "writePermission", "enabled",
             "grantUriPermissions", "authorities", "targetActivity", "directBootAware")
BOOL = {"allowBackup", "usesCleartextTraffic", "debuggable", "exported", "enabled",
        "grantUriPermissions", "directBootAware"}
OPTIONAL_ATTR = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,49}")


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular input file")
    with path.open("rb") as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("input exceeds byte limit")
    return data


def setting(node, key):
    value = node.get(NS + key)
    if value is not None and (not value or len(value) > 512 or not value.isprintable()):
        raise ValueError("invalid declaration")
    if key in BOOL and value not in (None, "true", "false"):
        raise ValueError("reviewed booleans must be explicitly literal")
    return value


def name(node):
    value = setting(node, "name")
    if value is None or not re.fullmatch(r"[A-Za-z_.][A-Za-z0-9_.$-]{0,199}", value):
        raise ValueError("missing or unresolved component/permission identity")
    return value


def simple_attrs(node, allowed=None):
    d = {}
    for k in node.attrib:
        if not k.startswith(NS) or not OPTIONAL_ATTR.fullmatch(label := k[len(NS):]) or (
                allowed is not None and label not in allowed):
            raise ValueError("unsupported XML behavior declaration")
        d[label] = setting(node, label)
    return d


def unique(values):
    results = list(values)
    if len(found := {json.dumps(x, sort_keys=True) for x in results}) != len(results):
        raise ValueError("duplicate declaration")
    return [json.loads(x) for x in sorted(found)]


def filter_info(node):
    groups = {"action": [], "category": [], "data": []}
    for child in node:
        if child.tag not in groups or len(child):
            raise ValueError("unsupported intent child declaration")
        groups[child.tag].append(simple_attrs(child, {"name"} if child.tag != "data" else None))
        if child.tag != "data":
            name(child)
    return {"attributes": simple_attrs(node), **{k: unique(v) for k, v in groups.items()}}


def component_info(node):
    groups = {"intent-filter": [], "meta-data": [], "grant-uri-permission": [], "path-permission": []}
    for child in node:
        if child.tag not in groups or (child.tag != "intent-filter" and len(child)):
            raise ValueError("unsupported component child")
        value = filter_info(child) if child.tag == "intent-filter" else simple_attrs(child)
        if child.tag == "meta-data":
            name(child)
        groups[child.tag].append(value)
    return {"attributes": {k: setting(node, k) for k in COMPONENT},
            **{k: unique(v) for k, v in groups.items()}}


def inspect(raw):
    text = raw.decode("utf-8")
    # Reject DTDs and entity declarations before parsing any document.
    if "\x00" in text or re.search(r"<!\s*(?:doctype|entity)", text, re.I):
        raise ValueError("document declarations are not allowed")
    root = ET.fromstring(text)
    if root.tag != "manifest" or root.get(NS + "sharedUserId") is not None:
        raise ValueError("unsupported manifest root")
    apps, permissions = [], {}
    for child in root:
        if child.tag == "application":
            apps.append(child)
        elif child.tag in ("uses-permission", "uses-permission-sdk-23"):
            lookup = f"{child.tag}:{name(child)}"
            if lookup in permissions or len(child):
                raise ValueError("duplicate or ambiguous permission declaration")
            permissions[lookup] = simple_attrs(child, {"name", "maxSdkVersion", "usesPermissionFlags"})
        else:
            raise ValueError("manifest has an unreviewed root element")
    if len(apps) != 1:
        raise ValueError("expected exactly one application")
    app = apps[0]
    components = {}
    for child in app:
        if child.tag not in KIND:
            raise ValueError("unreviewed application child")
        lookup = f"{child.tag}:{name(child)}"
        if lookup in components:
            raise ValueError("duplicate component identity")
        components[lookup] = component_info(child)
    return {"app": {k: setting(app, k) for k in APPLICATION},
            "permissions": permissions, "components": components}


def compare(actual, policy):
    if (set(policy) != EXPECTED_FIELDS | {"schema"} or type(policy["schema"]) is not int
            or policy["schema"] != 1 or any(not isinstance(policy[k], dict) for k in EXPECTED_FIELDS)
            or set(policy["app"]) != set(APPLICATION)):
        raise ValueError("unsupported policy format")
    changes = {}
    for section in sorted(EXPECTED_FIELDS):
        observed, approved = actual[section], policy[section]
        changes[section] = {"added": sorted(observed.keys() - approved.keys()),
                            "removed": sorted(approved.keys() - observed.keys()),
                            "changed": sorted(k for k in observed.keys() & approved.keys()
                                              if observed[k] != approved[k])}
    explicit_exports = all(c["attributes"]["exported"] in ("true", "false")
                           for c in actual["components"].values())
    needs_review = not explicit_exports or any(v for section in changes.values() for v in section.values())
    return {"schema": 1, "scope": "android_manifest_source_contract", "declared": actual,
            "every_component_export_explicit": explicit_exports, "differences": changes,
            "outcome": "review" if needs_review else "matches_approved",
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--policy", required=True, type=Path)
    a = p.parse_args(argv)
    try:
        result = compare(inspect(read(a.manifest)), read_object(read(a.policy)))
    except (OSError, ValueError, ET.ParseError, RecursionError):
        print("Manifest contract unavailable: check literal XML and the reviewed policy.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return int(result["outcome"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
