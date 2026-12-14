"""Verify the Android main-source network trust contract without network access."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
from xml.etree.ElementTree import ParseError

from check_manifest_resource_links import children, xml

NS = "{http://schemas.android.com/apk/res/android}"


def inspect(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("ordinary Android main source required")
    manifest = xml(root / "AndroidManifest.xml", "manifest")
    apps = manifest.findall("application")
    if len(apps) != 1 or (apps[0].get(NS+"usesCleartextTraffic"),
                          apps[0].get(NS+"networkSecurityConfig")) != ("false", "@xml/network_trust"):
        raise ValueError("application does not link the restrictive network policy")
    if any(n.tag.startswith("uses-permission") and n.get(NS+"name") == "android.permission.INTERNET"
           for n in manifest):
        raise ValueError("main manifest unexpectedly declares INTERNET")
    for folder in children(root/"res"):
        if folder.name.startswith("xml-") and folder.is_dir():
            override = folder/"network_trust.xml"
            if override.exists() or override.is_symlink():
                raise ValueError("unapproved qualified policy override")
    target = root/"res"/"xml"
    children(target)
    config = xml(target/"network_trust.xml", "network-security-config")

    def canonical(node):
        if (node.text or "").strip() or (node.tail or "").strip():
            raise ValueError("unexpected network policy text")
        return node.tag, node.attrib, [canonical(x) for x in node]

    expected = ("network-security-config", {}, [
        ("base-config", {"cleartextTrafficPermitted":"false"}, [
            ("trust-anchors", {}, [("certificates", {"src":"system"}, [])])])])
    if canonical(config) != expected:
        raise ValueError("only the restrictive base policy and system trust store are approved")
    return {"scope":"android_main_source","declares_internet_permission":False,
            "base_cleartext_permitted":False,"configured_trust_anchors":["system"],
            "app_defined_overrides":False,"runtime_qualified":False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("android_main", type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(inspect(args.android_main), indent=2))
    except (OSError, ValueError, ParseError, RecursionError) as exc:
        p.exit(2, f"Network trust check failed: {exc}\n")


if __name__=="__main__":
    main()
