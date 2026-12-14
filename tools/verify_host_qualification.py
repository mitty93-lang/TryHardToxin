#!/usr/bin/env python3
"""Verify saved host qualification evidence against its independently trusted ZIP hash."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import io
import json
from pathlib import Path
import stat
import sys
import zipfile
import zlib

from check_hardening import HEX, read_object

STAGES = ("host-tests", "compile", "catalog", "requirements-traceability", "source-integrity")
ALLOWED = {"qualification.json"} | {s + ".log" for s in STAGES}
MAX_ARCHIVE = 32 * 1024 * 1024
MAX_LOG = 10 * 1024 * 1024
MAX_REPORT = 32 * 1024
MAX_TOTAL = 24 * 1024 * 1024


def verified_bytes(path, expected):
    if not HEX.fullmatch(expected) or path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular archive and trusted SHA-256")
    with path.open("rb") as src:
        raw = src.read(MAX_ARCHIVE + 1)
    if len(raw) > MAX_ARCHIVE or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), expected):
        raise ValueError("archive byte limit or trusted digest mismatch")
    return raw


def checkpoint_state(report, rows):
    keys = {"planned_stages", "active_stage", "state"}
    present = keys & report.keys()
    if not present:
        return "legacy"
    if present != keys or report["planned_stages"] != list(STAGES):
        raise ValueError("incomplete or unknown checkpoint plan")
    state, active = report["state"], report["active_stage"]
    interrupted = [i for i,r in enumerate(rows) if r.get("reason") == "KeyboardInterrupt"]
    if state == "running":
        if len(rows) >= len(STAGES) or active not in (None, STAGES[len(rows)]) or interrupted:
            raise ValueError("inconsistent running checkpoint")
    elif state == "completed":
        if len(rows) != len(STAGES) or active is not None or interrupted:
            raise ValueError("inconsistent completed checkpoint")
    elif state == "interrupted":
        if not rows or active is not None or interrupted != [len(rows)-1] or rows[-1]["result"] != "incomplete":
            raise ValueError("inconsistent interrupted checkpoint")
    else:
        raise ValueError("unknown checkpoint state")
    return state


def inspect(raw, expected_manifest=None):
    with zipfile.ZipFile(io.BytesIO(raw)) as arc:
        members = {}
        for item in arc.infolist():
            name = item.filename
            limit = MAX_REPORT if name == "qualification.json" else MAX_LOG
            mode = stat.S_IFMT(item.external_attr >> 16)
            if (name not in ALLOWED or name in members or item.is_dir() or mode not in (0, stat.S_IFREG)
                    or item.flag_bits & 1 or item.file_size > limit):
                raise ValueError("unexpected or unsafe archive member")
            members[name] = item
        if "qualification.json" not in members or sum(m.file_size for m in members.values()) > MAX_TOTAL:
            raise ValueError("missing or oversized evidence")
        with arc.open(members["qualification.json"]) as report_file:
            report = read_object(report_file.read(MAX_REPORT + 1))
        anchor = report.get("source_manifest_sha256")
        if "source_manifest_sha256" in report and (not isinstance(anchor,str) or not HEX.fullmatch(anchor)):
            raise ValueError("invalid recorded source manifest digest")
        if expected_manifest is not None and (not HEX.fullmatch(expected_manifest) or
                                              anchor is None or not hmac.compare_digest(anchor,expected_manifest)):
            raise ValueError("saved evidence does not bind the expected source manifest")
        rows = report.get("stages")
        all_pass = report.get("all_required_pass")
        if not isinstance(rows, list) or not 0 <= len(rows) <= len(STAGES) or type(all_pass) is not bool:
            raise ValueError("unsupported qualification report")
        states = {}
        declared = {"qualification.json"}
        for stage, row in zip(STAGES, rows):
            name = stage + ".log"
            if not isinstance(row, dict) or row.get("stage") != stage or row.get("log") != name or name not in members:
                raise ValueError("unexpected stage order or missing referenced log")
            state, code, sha = row.get("result"), row.get("exit_code"), row.get("sha256")
            valid = (type(code) is int and ((code == 0 and state == "pass") or
                                            (code != 0 and state == "needs_rework"))) or (
                code is None and "exit_code" in row and state == "incomplete")
            if not valid or not isinstance(sha, str) or not HEX.fullmatch(sha):
                raise ValueError("contradictory stage result or invalid log digest")
            total, digest = 0, hashlib.sha256()
            with arc.open(members[name]) as log:
                while block := log.read(65536):
                    total += len(block)
                    if total > MAX_LOG:
                        raise ValueError("log exceeds byte limit")
                    digest.update(block)
            if total != members[name].file_size or not hmac.compare_digest(digest.hexdigest(), sha):
                raise ValueError("log size or digest mismatch")
            declared.add(name)
            states[stage] = state
        checkpoint = checkpoint_state(report, rows)
        coherent = len(states) == len(STAGES) and all(s == "pass" for s in states.values())
        if declared != set(members) or coherent != all_pass:
            raise ValueError("extra logs or incorrect aggregate result")
    return {"schema": 1, "scope": "archived_host_qualification",
            "verified_logs": len(states), "checkpoint_state": checkpoint, "stages": {s: states.get(s, "unrecorded") for s in STAGES},
            "complete_record_set": len(states) == len(STAGES),
            "outcome": "verified_pass" if coherent else "verified_review",
            **({"source_manifest_sha256":anchor,"expected_manifest_matched":expected_manifest is not None} if anchor else {}),
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--expect-sha256", required=True)
    p.add_argument("--expect-manifest-sha256",help="required independently trusted source manifest digest recorded by the host run")
    a = p.parse_args(argv)
    try:
        result = inspect(verified_bytes(a.archive, a.expect_sha256), a.expect_manifest_sha256)
    except (OSError, ValueError, EOFError, zipfile.BadZipFile, zlib.error, RuntimeError,
            NotImplementedError, RecursionError):
        print("Evidence could not be verified. Check the trusted archive hash and saved host reports.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["outcome"] == "verified_pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
