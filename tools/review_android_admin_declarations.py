#!/usr/bin/env python3
"""Review the Android source admin receiver and its declared XML policy grants offline."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

from check_hardening import read_object
from review_android_manifest_contract import NS, read

META = "android.app.device_admin"
ACTION = "android.app.action.DEVICE_ADMIN_ENABLED"
BIND = "android.permission.BIND_DEVICE_ADMIN"
RESOURCE = re.compile(r"@xml/([a-z][a-z0-9_]{0,79})")
IDENTIFIER = re.compile(r"[A-Za-z_.][A-Za-z0-9_.]{0,199}")
QUALIFIER = re.compile(r"xml(?:-[A-Za-z0-9+]{1,20}){0,10}")
GRANT = re.compile(r"[a-z][a-z0-9-]{0,63}")


def xml(path):
    value = read(path).decode("utf-8")
    if "\x00" in value or re.search(r"<!\s*(?:DOCTYPE|ENTITY)", value, re.I):
        raise ValueError("unsupported XML document declaration")
    return ET.fromstring(value)


def receiver_info(manifest_path):
    root = xml(manifest_path)
    apps = root.findall("application") if root.tag == "manifest" else []
    if len(apps) != 1:
        raise ValueError("expected one application in the source manifest")
    rows = []
    for node in apps[0].findall("receiver"):
        for m in node.findall("meta-data"):
            if m.get(NS+"name") != META:
                continue
            receiver_name = node.get(NS+"name")
            ref = m.get(NS+"resource")
            if not isinstance(receiver_name, str) or not IDENTIFIER.fullmatch(receiver_name) or (
                    not isinstance(ref, str) or not RESOURCE.fullmatch(ref) or m.get(NS+"value") is not None):
                raise ValueError("nonliteral receiver or resource reference")
            if len(m) or set(m.attrib) != {NS+"name", NS+"resource"}:
                raise ValueError("unsupported admin metadata shape")
            actions = sorted(action.get(NS+"name", "") for action in node.findall("intent-filter/action"))
            if any(not IDENTIFIER.fullmatch(action) for action in actions) or len(set(actions)) != len(actions):
                raise ValueError("ambiguous receiver actions")
            exported = node.get(NS+"exported")
            binding = node.get(NS+"permission")
            if exported not in (None, "true", "false") or (
                    binding is not None and not IDENTIFIER.fullmatch(binding)):
                raise ValueError("nonliteral receiver export or binding")
            rows.append({"receiver": receiver_name, "resource": ref, "exported": exported,
                         "binding_permission": binding, "actions": actions})
    if len(rows) != 1:
        raise ValueError("expected exactly one Device Admin metadata binding")
    return rows[0]


def grant_list(path):
    root = xml(path)
    if root.tag != "device-admin" or root.attrib or (root.text or "").strip():
        raise ValueError("unsupported Device Admin declaration")
    policy = list(root)
    if len(policy) != 1 or policy[0].tag != "uses-policies" or policy[0].attrib or (policy[0].text or "").strip():
        raise ValueError("expected a single explicit uses-policies element")
    result = []
    for g in policy[0]:
        if (not GRANT.fullmatch(g.tag) or len(g) or g.attrib or (g.text or "").strip() or (g.tail or "").strip()
                or g.tag in result):
            raise ValueError("unsupported, duplicate or nested Device Admin grant")
        result.append(g.tag)
    return sorted(result)


def resources(root, ref):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected a regular resource directory")
    filename = RESOURCE.fullmatch(ref)[1] + ".xml"
    found = {}
    for i, path in enumerate(root.iterdir()):
        if i >= 512:
            raise ValueError("resource directory exceeds scan limit")
        if not QUALIFIER.fullmatch(path.name):
            continue
        if path.is_symlink() or not path.is_dir():
            raise ValueError("unsupported XML resource directory")
        target = path / filename
        if target.exists() or target.is_symlink():
            found[path.name] = grant_list(target)
    if "xml" not in found:
        raise ValueError("the referenced resource has no default XML definition")
    return dict(sorted(found.items()))


def check(manifest, resource_dir, policy):
    keys = {"receiver", "resource", "exported", "binding_permission", "actions", "grants"}
    if (set(policy) != keys | {"schema"} or type(policy["schema"]) is not int or policy["schema"] != 1
            or not isinstance(policy["grants"], dict) or "xml" not in policy["grants"]):
        raise ValueError("unexpected reviewed policy")
    for variant, grants in policy["grants"].items():
        if (not QUALIFIER.fullmatch(variant) or not isinstance(grants, list)
                or not all(isinstance(g, str) and GRANT.fullmatch(g) for g in grants)
                or sorted(set(grants)) != grants):
            raise ValueError("policy grants must be distinct, sorted literal names")
    receiver = receiver_info(manifest)
    declared = dict(receiver, grants=resources(resource_dir, receiver["resource"]))
    diff = {k: {"declared": declared[k], "approved": policy[k]} for k in sorted(keys) if declared[k] != policy[k]}
    guards = receiver["binding_permission"] == BIND and receiver["exported"] == "true" and ACTION in receiver["actions"]
    return {"schema": 1, "scope": "android_source_device_admin_declarations",
            "declared": declared, "required_receiver_guards": guards, "differences": diff,
            "outcome": "matches_approved" if guards and not diff else "review",
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--res-dir", required=True, type=Path)
    p.add_argument("--policy", required=True, type=Path)
    a = p.parse_args(argv)
    try:
        result = check(a.manifest, a.res_dir, read_object(read(a.policy)))
    except (OSError, ValueError, RecursionError, ET.ParseError):
        print("Admin declaration review unavailable: check the literal manifest, default XML and reviewed policy.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(result["outcome"] != "matches_approved")


if __name__ == "__main__":
    raise SystemExit(main())
