#!/usr/bin/env python3
"""Compare reported Android partition patch dates with explicit owner policy."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile
import zlib

from check_hardening import HEX, MAX_BYTES, load_bytes, read_object, reported_day
from verify_evidence_bundle import MAX_ARCHIVE, RECEIPT, review_archive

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


def load_zip(path, expected, *, compare=False):
    review_archive(path, expected)
    with path.open("rb") as stream:
        raw = stream.read(MAX_ARCHIVE + 1)
    if len(raw) > MAX_ARCHIVE or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("archive no longer matches the trusted digest")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        manifest_names = [name for name in archive.namelist()
                          if name.startswith("audit/") and name.endswith("/" + RECEIPT)]
        if len(manifest_names) != 1:
            raise ValueError("select an archive containing exactly one completed audit")
        folder = manifest_names[0].rsplit("/", 1)[0]
        output = {}
        for name in ("after.json", "before.json") if compare else ("after.json",):
            member = archive.getinfo(f"{folder}/{name}")
            if member.file_size > MAX_BYTES:
                raise ValueError("saved audit exceeds byte limit")
            with archive.open(member) as stream:
                data = stream.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError("saved audit exceeds byte limit")
            output[name] = data
        return output


def load_folder(path, compare):
    manifest = read_object(load_bytes(path/"manifest.sha256.json"))
    output = {}
    for name in ("after.json", "before.json") if compare else ("after.json",):
        data = load_bytes(path/name)
        expected = manifest.get(name)
        if not isinstance(expected, str) or not HEX.fullmatch(expected) or hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("audit snapshot does not match its supplied manifest")
        output[name] = data
    return output


def properties(data):
    result = read_object(data).get("properties")
    if not isinstance(result, dict):
        raise ValueError("audit does not contain a properties object")
    return result


def checked_policy(as_of_text, rows):
    as_of = reported_day(as_of_text)
    if as_of is None or not isinstance(rows, dict) or not rows:
        raise ValueError("patch policy requires an as_of date and requested layer floors")
    floors = {}
    for layer, value in rows.items():
        day = reported_day(value)
        if layer not in LAYERS or day is None or day > as_of:
            raise ValueError("unknown layer or invalid policy floor")
        floors[layer] = day
    return as_of, floors


def file_policy(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("policy must be an ordinary file")
    with path.open("rb") as stream:
        raw = stream.read(4097)
    if len(raw) > 4096:
        raise ValueError("patch policy exceeds 4 KiB")
    data = read_object(raw)
    if set(data) != {"schema", "as_of", "floors"} or type(data["schema"]) is not int or data["schema"] != 1:
        raise ValueError("expected patch policy schema 1 with as_of and floors")
    return (*checked_policy(data["as_of"], data["floors"]), hashlib.sha256(raw).hexdigest())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="completed audit folder or independently verified single-audit ZIP")
    parser.add_argument("--archive-sha256", help="trusted SHA-256 for ZIP input")
    parser.add_argument("--as-of", metavar="YYYY-MM-DD")
    parser.add_argument("--policy-file", type=Path, help="saved version-1 JSON policy for repeatable evaluations")
    parser.add_argument("--floor", action="append", metavar="LAYER=YYYY-MM-DD")
    parser.add_argument("--compare-before", action="store_true", help="include before/after floor-state transitions")
    args = parser.parse_args(argv)
    chosen_digest = None
    try:
        if args.policy_file is not None:
            if args.as_of or args.floor:
                raise ValueError("choose a policy file or explicit floor dates, not both")
            as_of, floors, chosen_digest = file_policy(args.policy_file)
        else:
            rows = {}
            for entry in args.floor or ():
                layer, sep, value = entry.partition("=")
                if not sep or layer in rows:
                    raise ValueError("each explicit floor requires a distinct LAYER=YYYY-MM-DD")
                rows[layer] = value
            as_of, floors = checked_policy(args.as_of, rows)
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    try:
        snapshots = (load_zip(args.report, args.archive_sha256, compare=args.compare_before)
                     if args.archive_sha256 is not None else load_folder(args.report, args.compare_before))
        result = evaluate(properties(snapshots["after.json"]), floors, as_of)
        if args.compare_before:
            before = evaluate(properties(snapshots["before.json"]), floors, as_of)
            result["transitions"] = [{"layer": a["layer"], "before": b["state"], "after": a["state"]}
                                     for b, a in zip(before["controls"], result["controls"], strict=True)]
    except (OSError, ValueError, RecursionError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error, NotImplementedError):
        print("Patch policy unavailable: verify audit files and manifest.", file=sys.stderr)
        return 2
    if chosen_digest is not None:
        result["policy_sha256"] = chosen_digest
    print(json.dumps(result, indent=2))
    return int(result["outcome"] != "matches")


if __name__ == "__main__":
    raise SystemExit(main())
