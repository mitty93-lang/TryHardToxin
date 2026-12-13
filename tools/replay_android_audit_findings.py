#!/usr/bin/env python3
"""Recompute audit-only findings from saved canonical emulator snapshots offline."""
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tryhardtoxin import assess
from check_hardening import MAX_BYTES, read_object
from review_android_qualification_matrix import APIS, result_for, valid_result
from review_qualification_run_binding import bind, metadata
from verify_evidence_bundle import MAX_ARCHIVE, RECEIPT


def snapshot(raw):
    source = read_object(raw)
    for key in ("properties", "settings", "observations"):
        if not isinstance(source.get(key), dict):
            raise ValueError("invalid archived snapshot")
    for key in ("properties", "settings"):
        if any(v is not None and not isinstance(v, str) for v in source[key].values()):
            raise ValueError("invalid archived value")
    for value in source["observations"].values():
        if (not isinstance(value, dict) or not isinstance(value.get("status"), str)
                or not isinstance(value.get("output"), str)):
            raise ValueError("invalid archived observation")
    return source


def replay_report(before, after, findings):
    actual = read_object(findings)
    if (set(actual) != {"findings", "intelligence_timestamp", "intel_sources"}
            or actual["intelligence_timestamp"] is not None or actual["intel_sources"] is not None
            or not isinstance(actual["findings"], list) or len(actual["findings"]) > 512):
        raise ValueError("only archived audit-only, no-intelligence findings accepted")
    initial, final = snapshot(before), snapshot(after)
    recomputed = assess(final, None)
    return {"observations": len(final["observations"]), "recorded_findings": len(actual["findings"]),
            "replayed_findings": len(recomputed), "all_findings_match": recomputed == actual["findings"],
            "snapshot_bytes_equal": before == after,
            "snapshot_values_equal": initial == final}


def replay_archive(path, expected_size, expected_digest, api):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != expected_size:
        raise ValueError("audit archive differs from trusted record")
    result = result_for(path, expected_digest)
    with path.open("rb") as source:
        raw = source.read(MAX_ARCHIVE + 1)
    if len(raw) != expected_size or hashlib.sha256(raw).hexdigest() != expected_digest:
        raise ValueError("audit archive changed during read")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        folders = {n.rsplit("/", 1)[0] for n in archive.namelist()
                   if n.startswith("audit/") and n.endswith("/" + RECEIPT)}
        if len(folders) != 1:
            raise ValueError("expected one canonical audit result per emulator")
        folder = next(iter(folders))
        docs = []
        for filename in ("before.json", "after.json", "findings.json"):
            item = archive.getinfo(f"{folder}/{filename}")
            if item.file_size > MAX_BYTES:
                raise ValueError("audit document exceeds byte cap")
            with archive.open(item) as source:
                data = source.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError("audit document exceeds byte cap")
            docs.append(data)
    return dict(replay_report(*docs), exact_emulator_scope_passed=valid_result(result, api))


def replay(doc, run, head, archives):
    records = bind(doc, run, head)
    if set(archives) != set(APIS):
        raise ValueError("requires one archive for each exact emulator API")
    results = {api: replay_archive(archives[api], records[api][1], records[api][2], api) for api in APIS}
    matched = all(r["all_findings_match"] and r["snapshot_bytes_equal"] and r["snapshot_values_equal"]
                  and r["exact_emulator_scope_passed"] for r in results.values())
    return {"schema": 1, "scope": "canonical_emulator_audit_only_findings_replay",
            "run_id": run, "head_sha": head, "api_results": results, "audits": len(results),
            "total_replayed_findings": sum(r["replayed_findings"] for r in results.values()),
            "outcome": "recorded_findings_reproduced" if matched else "review", "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metadata", type=Path, required=True)
    p.add_argument("--run-id", type=int, required=True)
    p.add_argument("--head-sha", required=True)
    p.add_argument("--bundle", nargs=2, action="append", required=True, metavar=("API", "ZIP"))
    a = p.parse_args(argv)
    try:
        paths = {api: Path(name) for api, name in a.bundle}
        if len(paths) != len(a.bundle):
            raise ValueError("duplicate emulator API")
        result = replay(metadata(a.metadata), a.run_id, a.head_sha, paths)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, EOFError, RecursionError,
            zipfile.BadZipFile, zlib.error, NotImplementedError):
        print("Findings replay unavailable: verify the trusted run and original no-intelligence audit ZIPs.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(result["outcome"] != "recorded_findings_reproduced")


if __name__ == "__main__":
    raise SystemExit(main())
