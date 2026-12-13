#!/usr/bin/env python3
"""Compare two exact canonical Android qualification runs offline."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import sys
import zipfile
import zlib

from check_hardening import BUILD, RULES, HEX
from review_android_qualification_matrix import APIS, REQUIRED, result_for
from review_qualification_run_binding import bind, metadata

CONTROL_IDS = frozenset(x[0] for x in RULES + BUILD) | {
    "selinux_enforcing", "framework_patch_floor"}
STATUS = {"matches", "not_matching", "unverified"}


def load_run(info, run, head, paths):
    records = bind(metadata(info), run, head)
    reports = {}
    for api in APIS:
        path = paths[api]
        _, size, digest = records[api]
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
            raise ValueError("unbound archive")
        report = result_for(path, digest)
        if report.get("requested_api") != api:
            raise ValueError("archive scope differs")
        if not isinstance(report.get("checks"), dict):
            raise ValueError("no stage results")
        reports[api] = report
    return reports


def controls(report):
    section = report.get("postcondition_review")
    if section is None:
        return {}
    if not isinstance(section, dict) or type(section.get("schema")) is not int or section["schema"] != 1 or not isinstance(section.get("controls"), list):
        raise ValueError("unsupported control evidence")
    result = {}
    for row in section["controls"]:
        if not isinstance(row, dict):
            raise ValueError("invalid control row")
        key, state = row.get("control"), row.get("status")
        if not isinstance(key, str) or key not in CONTROL_IDS or key in result or not isinstance(state, str) or state not in STATUS:
            raise ValueError("unknown or repeated control")
        result[key] = state
    return result


def stage(value):
    if value == "pass":
        return "pass"
    if value == "fail":
        return "fail"
    return "unrecorded"


def changed(a, b):
    return "unrecorded" if a is None or b is None else "same" if a == b else "changed"


def digest(value):
    return value if isinstance(value, str) and HEX.fullmatch(value) else None


def image(report, api):
    text = report.get("image")
    parts = text.split(";") if isinstance(text, str) else []
    if len(parts) != 4 or parts[:2] != ["system-images", "android-" + api] or not all(parts[2:]):
        return None
    return text


def exact_platform(report, api):
    major, _, minor = api.partition(".")
    if report.get("reported_sdk") != major:
        return False
    full, reported_minor = report.get("reported_full_sdk"), report.get("reported_minor_sdk")
    if minor:
        return full == api and reported_minor in ("", minor)
    return full in ("", api, api + ".0") and reported_minor in ("", "0")


def compare(base, candidate):
    results = {}
    issues = False
    for api in APIS:
        old, new = base[api], candidate[api]
        stages = {key: [stage(r["checks"].get(key)) for r in (old, new)] for key in REQUIRED}
        old_c, new_c = controls(old), controls(new)
        rows = {key: [old_c.get(key, "unrecorded"), new_c.get(key, "unrecorded")]
                for key in sorted(old_c.keys() | new_c.keys())
                if old_c.get(key) != new_c.get(key)}
        image_change = changed(image(old, api), image(new, api))
        fingerprint = changed(*(r.get("build_fingerprint") if isinstance(r.get("build_fingerprint"), str)
                                and r["build_fingerprint"] else None for r in (old, new)))
        app, test = (changed(*(digest(r.get(field)) for r in (old, new)))
                     for field in ("apk_sha256", "test_apk_sha256"))
        exact = [exact_platform(r, api) for r in (old, new)]
        overall = [stage(r.get("result")) for r in (old, new)]
        issues |= (not all(exact) or overall[1] != "pass" or any(tr[1] != "pass" for tr in stages.values()) or bool(rows) or
                   image_change != "same" or fingerprint != "same" or
                   not old_c or not new_c or "unrecorded" in (app, test))
        results[api] = {"lost_passes": [k for k, v in stages.items() if v[0] == "pass" and v[1] != "pass"],
                        "new_passes": [k for k, v in stages.items() if v[0] != "pass" and v[1] == "pass"],
                        "stages": stages, "changed_controls": rows,
                        "exact_platform": exact, "overall": overall,
                        "unchanged_recorded_controls": len(old_c.keys() & new_c.keys()) - sum(k in old_c and k in new_c for k in rows),
                        "image": image_change, "fingerprint": fingerprint, "app_apk": app, "test_apk": test}
    return {"schema": 1, "scope": "archived_android_emulator_trend",
            "apis": results, "outcome": "review" if issues else "no_observed_regression",
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "candidate"):
        p.add_argument("--" + name, nargs=6, required=True,
                       metavar=("METADATA", "RUN", "HEAD", "API35", "API36", "API37.2"))
    args = p.parse_args(argv)
    try:
        base, candidate = (load_run(Path(x[0]), int(x[1]), x[2], dict(zip(APIS, map(Path, x[3:]))))
                           for x in (args.base, args.candidate))
        if int(args.base[1]) == int(args.candidate[1]):
            raise ValueError("choose distinct runs")
        result = compare(base, candidate)
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile, RecursionError, zlib.error):
        print("Trend unavailable: check two distinct canonical runs and their exact archived inputs.", file=sys.stderr)
        return 2
    result["base"] = {"run": int(args.base[1]), "head": args.base[2]}
    result["candidate"] = {"run": int(args.candidate[1]), "head": args.candidate[2]}
    print(json.dumps(result, indent=2))
    return int(result["outcome"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
