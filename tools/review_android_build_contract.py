#!/usr/bin/env python3
"""Compare the literal Android app build declarations with a reviewed local contract."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import re
import sys

from check_hardening import read_object

LIMIT = 128 * 1024
TOKENS = re.compile(r"""(?P<comment>//[^\n]*|/\*[\s\S]*?\*/)|(?P<string>'[^'\n\\]*'|"[^"\n\\]*")|(?P<word>[A-Za-z0-9_.]+)|(?P<separator>[{};\n])|(?P<space>[ \t\r]+)|(?P<op>[=(),:\[\]+-])""")
RELEASE = re.compile(r"[0-9]{1,5}\.[0-9]{1,5}\.[0-9]{1,5}")
INTEGER = re.compile(r"[1-9][0-9]{0,3}")
GRADE_JAVA = re.compile(r"JavaVersion\.VERSION_([1-9][0-9]{0,2})")
MODULE = re.compile(r"[a-zA-Z0-9_.-]{1,100}:[a-zA-Z0-9_.-]{1,100}")
KEYS = {"compile_sdk", "min_sdk", "target_sdk", "java_source", "java_target", "android_gradle_plugin", "instrumentation"}


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular file")
    with path.open("rb") as f:
        raw = f.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("input size exceeded")
    return raw


def statements(source):
    stack, locs, current = [], {}, []
    pos = 0
    while pos < len(source):
        match = TOKENS.match(source, pos)
        if not match:
            raise ValueError("unsupported Groovy syntax")
        pos = match.end()
        token, kind = match.group(), match.lastgroup
        if kind == "space" or kind == "comment":
            continue
        if token == "{":
            if len(stack) >= 24 or len(current) != 1 or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", current[0]):
                raise ValueError("unsupported block declaration")
            stack.append(current.pop())
            path = tuple(stack)
            if path in locs:
                raise ValueError("repeated build block")
            locs[path] = []
        elif token in ("}", ";", "\n"):
            if current:
                locs.setdefault(tuple(stack), []).append(tuple(current))
                current.clear()
            if token == "}":
                if not stack:
                    raise ValueError("unbalanced blocks")
                stack.pop()
        else:
            current.append(token)
    if stack:
        raise ValueError("unbalanced blocks")
    if current:
        locs.setdefault((), []).append(tuple(current))
    return locs


def declaration(locs, path, key):
    matches = [args[1:] for args in locs.get(path, ()) if args[0] == key]
    if len(matches) != 1:
        raise ValueError("required declaration not unique")
    vals = matches[0]
    if len(vals) == 2 and vals[0] == "=":
        vals = vals[1:]
    if len(vals) != 1:
        raise ValueError("unsupported nonliteral declaration")
    return vals[0]


def numeric(value):
    if not isinstance(value, str) or not INTEGER.fullmatch(value):
        raise ValueError("SDK declaration is not a plain integer")
    return int(value)


def java(value):
    match = GRADE_JAVA.fullmatch(value)
    if not match:
        raise ValueError("Java declaration is not a static JavaVersion")
    return int(match[1])


def quoted(value):
    if len(value) < 2 or value[0] not in ("'", '"') or value[-1] != value[0]:
        raise ValueError("expected literal string")
    return value[1:-1]


def inspect(root_source, app_source):
    root, app = statements(root_source), statements(app_source)
    if set(root) != {("plugins",)}:
        raise ValueError("unreviewed root build blocks")
    supported = {("plugins",), ("android",), ("android", "defaultConfig"),
                 ("android", "compileOptions"), ("dependencies",)}
    if set(app) != supported:
        raise ValueError("unreviewed app build blocks")
    for loc, raw in ((root, True), (app, False)):
        pins = loc[("plugins",)]
        if len(pins) != 1:
            raise ValueError("unexpected plugin declarations")
        pin = pins[0]
        if pin[:1] != ("id",) or len(pin) != (6 if raw else 2) or quoted(pin[1]) != "com.android.application":
            raise ValueError("unexpected Android app plugin declaration")
        if raw:
            if pin[2] != "version" or pin[4:] != ("apply", "false"):
                raise ValueError("unexpected Android root plugin syntax")
            agp = quoted(pin[3])
            if not RELEASE.fullmatch(agp):
                raise ValueError("Android plugin is not pinned")
    allowed = {("android",): {"namespace", "compileSdk"},
               ("android", "defaultConfig"): {"applicationId", "minSdk", "targetSdk", "versionCode",
                                                "versionName", "testInstrumentationRunner"},
               ("android", "compileOptions"): {"sourceCompatibility", "targetCompatibility"}}
    if any(any(row[0] not in names for row in app[block]) for block, names in allowed.items()):
        raise ValueError("unreviewed declaration in modeled block")
    deps = {}
    for row in app[("dependencies",)]:
        if len(row) != 2 or row[0] != "androidTestImplementation":
            raise ValueError("unreviewed dependency declaration")
        module, _, version = quoted(row[1]).rpartition(":")
        if not MODULE.fullmatch(module) or not RELEASE.fullmatch(version) or module in deps:
            raise ValueError("dependency is unpinned or repeated")
        deps[module] = version
    cfg = ("android", "defaultConfig")
    comp = ("android", "compileOptions")
    return {"compile_sdk": numeric(declaration(app, ("android",), "compileSdk")),
            "min_sdk": numeric(declaration(app, cfg, "minSdk")), "target_sdk": numeric(declaration(app, cfg, "targetSdk")),
            "java_source": java(declaration(app, comp, "sourceCompatibility")),
            "java_target": java(declaration(app, comp, "targetCompatibility")),
            "android_gradle_plugin": agp, "instrumentation": deps}


def validate_policy(doc):
    if set(doc) != KEYS | {"schema"} or type(doc["schema"]) is not int or doc["schema"] != 1:
        raise ValueError("unexpected policy structure")
    for k in ("compile_sdk", "target_sdk", "min_sdk", "java_source", "java_target"):
        if type(doc[k]) is not int or not 1 <= doc[k] <= 9999:
            raise ValueError("missing or invalid policy number")
    v, deps = doc["android_gradle_plugin"], doc["instrumentation"]
    if (not isinstance(v, str) or not RELEASE.fullmatch(v) or not isinstance(deps, dict) or not deps
            or any(not MODULE.fullmatch(k) or not isinstance(p, str) or not RELEASE.fullmatch(p)
                   for k, p in deps.items())
            or not doc["min_sdk"] <= doc["target_sdk"] <= doc["compile_sdk"]):
        raise ValueError("invalid app build policy")
    return {k: doc[k] for k in KEYS}


def review(observed, expected):
    changes = {k: {"declared": observed[k], "approved": expected[k]}
               for k in sorted(KEYS) if observed[k] != expected[k]}
    sdk_ordered = observed["min_sdk"] <= observed["target_sdk"] <= observed["compile_sdk"]
    return {"schema": 1, "scope": "literal_android_build_declarations", "declared": observed,
            "sdk_levels_ordered": sdk_ordered, "differences": changes,
            "outcome": "matches_approved" if sdk_ordered and not changes else "review",
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root-build", required=True, type=Path)
    p.add_argument("--app-build", required=True, type=Path)
    p.add_argument("--policy", required=True, type=Path)
    a = p.parse_args(argv)
    try:
        actual = inspect(read(a.root_build).decode("utf-8"), read(a.app_build).decode("utf-8"))
        result = review(actual, validate_policy(read_object(read(a.policy))))
    except (OSError, ValueError, RecursionError):
        print("Build contract unavailable: verify the local Groovy declarations and reviewed policy.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return int(result["outcome"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
