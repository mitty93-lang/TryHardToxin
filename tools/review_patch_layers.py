#!/usr/bin/env python3
"""Compare reported Android partition patch dates with explicit owner policy."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import json
from pathlib import Path
import sys

from check_hardening import HEX, load_bytes, read_object, reported_day

LAYERS = {
    "system": ("ro.build.version.security_patch",),
    "vendor": ("ro.vendor.build.version.security_patch", "ro.vendor.build.security_patch"),
    "boot": ("ro.bootimage.build.version.security_patch",),
}


def evaluate(properties, floors, as_of):
    controls = []
    for layer, keys in LAYERS.items():
        if layer not in floors:
            continue
        raw = [properties[key] for key in keys if key in properties
               and properties[key] not in ("", None)]
        dates = [reported_day(value) for value in raw]
        valid = {value for value in dates if value is not None}
        if len(valid) > 1:
            state = "conflicting"
        elif not valid or None in dates:
            state = "unverified"
        elif next(iter(valid)) > as_of:
            state = "future_dated"
        else:
            state = "matches" if next(iter(valid)) >= floors[layer] else "below_floor"
        controls.append({"layer": layer, "state": state, "floor": floors[layer].isoformat()})
    states = ("matches", "below_floor", "unverified", "conflicting", "future_dated")
    counts = {name: sum(row["state"] == name for row in controls) for name in states}
    return {"schema": 1, "as_of": as_of.isoformat(), "counts": counts, "controls": controls,
            "outcome": "matches" if counts["matches"] == len(controls) else "review"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_dir", type=Path, help="completed authorized audit folder")
    parser.add_argument("--as-of", required=True, metavar="YYYY-MM-DD")
    parser.add_argument("--floor", required=True, action="append", metavar="LAYER=YYYY-MM-DD")
    args = parser.parse_args(argv)
    as_of = reported_day(args.as_of)
    if as_of is None:
        parser.error("--as-of requires a valid YYYY-MM-DD date")
    floors = {}
    for entry in args.floor:
        layer, sep, value = entry.partition("=")
        day = reported_day(value)
        if not sep or layer not in LAYERS or layer in floors or day is None or day > as_of:
            parser.error("--floor requires a distinct system, vendor or boot layer and a valid date on or before --as-of")
        floors[layer] = day
    try:
        manifest = read_object(load_bytes(args.report_dir / "manifest.sha256.json"))
        expected = manifest.get("after.json")
        data = load_bytes(args.report_dir / "after.json")
        if not isinstance(expected, str) or not HEX.fullmatch(expected) or hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("after.json does not match its supplied manifest")
        properties = read_object(data).get("properties")
        if not isinstance(properties, dict):
            raise ValueError("audit does not contain a properties object")
        result = evaluate(properties, floors, as_of)
    except (OSError, ValueError, RecursionError):
        print("Patch policy unavailable: verify audit files and manifest.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(result["outcome"] != "matches")


if __name__ == "__main__":
    raise SystemExit(main())
