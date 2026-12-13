#!/usr/bin/env python3
"""Check that the human requirements document matches the canonical JSON ledger."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path
import posixpath
import re

if __package__:
    from .check_hardening import read_object
else:
    from check_hardening import read_object

LIMIT = 256 * 1024
ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"THT-R[0-9]{2}")
HEADER = re.compile(r"## (THT-R[0-9]{2}) — (\S.*)")
LINK = re.compile(r"\[([^\[\]\n]+)\]\(([A-Za-z0-9_.\-/]+)\)")
SEGMENT = re.compile(r"[A-Za-z0-9_.-]{1,120}")
LABELS = {"requirement": "Requirement", "acceptance": "Acceptance",
          "status": "Current planning status", "trace": "Traceability"}


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("requirements data must be regular")
    with path.open("rb") as f:
        raw = f.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("requirements data exceeds limit")
    return raw


def normalized(s):
    return " ".join(s.split())


def valid_source(path):
    return isinstance(path, str) and bool(path) and all(
        SEGMENT.fullmatch(x) and not x.endswith(".") for x in path.split("/"))


def ledger_rows(doc):
    xs = doc.get("tracks")
    if type(doc.get("schema")) is not int or doc["schema"] != 1 or not isinstance(xs, list) or not 1 <= len(xs) <= 99:
        raise ValueError("unsupported requirements ledger")
    rows = {}
    for r in xs:
        if not isinstance(r, dict):
            raise ValueError("malformed requirement")
        name = r.get("id")
        paths = r.get("paths")
        if (not isinstance(name, str) or not ID.fullmatch(name) or name in rows or
                any(not isinstance(r.get(k), str) or not normalized(r[k])
                    for k in ("title", "requirement", "acceptance", "status"))
                or r["status"] not in ("open", "partial", "qualified")
                or not isinstance(paths, list) or not paths or not all(valid_source(p) for p in paths)
                or len(set(paths)) != len(paths)):
            raise ValueError("malformed or repeated requirement fields/paths")
        rows[name] = r
    return rows


def md_sections(source):
    rows = {}
    current = None
    for line in source.splitlines():
        if line.startswith("## "):
            current = None
            found = HEADER.fullmatch(line)
            if found:
                name, title = found.groups()
                if name in rows:
                    raise ValueError("duplicate Markdown requirement")
                current = {"title": title}
                rows[name] = current
            elif line.startswith("## THT-R"):
                raise ValueError("unsupported Markdown requirement heading")
        elif current is not None:
            for field, label in LABELS.items():
                mark = f"**{label}:** "
                if line.startswith(mark):
                    if field in current:
                        raise ValueError("duplicate Markdown requirement field")
                    current[field] = line[len(mark):]
    return rows


def paths_in(line):
    found, paths = [], []
    for token in line.split(" · "):
        match = LINK.fullmatch(token)
        if not match:
            raise ValueError("unreviewed Markdown trace link form")
        raw = match[2]
        # docs/REQUIREMENTS.md may link to its sibling files or ascend once to repository root.
        target = raw[3:] if raw.startswith("../") else raw
        if not valid_source(target):
            raise ValueError("unreviewed Markdown link destination")
        resolved = posixpath.normpath(posixpath.join("docs", raw))
        if resolved in found:
            raise ValueError("duplicate Markdown trace path")
        found.append(resolved)
        paths.append(resolved)
    return set(paths)


def compare(doc, markdown):
    canonical, public = ledger_rows(doc), md_sections(markdown)
    missing, extra = sorted(canonical.keys() - public.keys()), sorted(public.keys() - canonical.keys())
    differences = {}
    total = 0
    for name, row in canonical.items():
        total += len(row["paths"])
        if name not in public:
            continue
        main = public[name]
        wrong = []
        for k in ("title", "requirement", "acceptance", "status"):
            v = main.get(k, "")
            if k == "status":
                v = v.removesuffix(".")
            if normalized(v) != normalized(row[k]):
                wrong.append(k)
        paths = paths_in(main["trace"]) if "trace" in main else set()
        wanted = set(row["paths"])
        if wrong or paths != wanted:
            differences[name] = {"field_drift": wrong, "missing_source_paths": sorted(wanted-paths),
                                 "extra_source_paths": sorted(paths-wanted)}
    return {"scope": "requirements_documentation_parity", "requirements": len(canonical),
            "declared_trace_links": total, "missing_sections": missing, "extra_sections": extra,
            "differences": differences, "documentation_parity_valid": not (missing or extra or differences),
            "production_qualified": False}


def verify_docs(root=ROOT):
    try:
        root=Path(root)
        return compare(read_object(read(root/"requirements.json")), read(root/"docs/REQUIREMENTS.md").decode("utf-8"))
    except (OSError, ValueError, RecursionError):
        return {"scope": "requirements_documentation_parity", "error": "unsupported or unreadable requirements format",
                "documentation_parity_valid": False, "production_qualified": False}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=ROOT)
    result=verify_docs(p.parse_args().root)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["documentation_parity_valid"] else 2)
