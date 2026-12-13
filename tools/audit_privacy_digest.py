#!/usr/bin/env python3
"""Create a shareable count-only digest of an authorized Android audit."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
from collections import Counter
import hashlib
import hmac
import json
from pathlib import Path
import sys

from check_hardening import HEX, load_bytes, reject_duplicates

AUDIT = "after.json"
FINDINGS = "findings.json"
STATUSES = {
    "pass": "reported_pass", "configured": "reported_pass",
    "not_configured": "reported_not_configured", "review": "needs_review",
    "manual_review": "needs_review", "potential_patch_gap": "needs_review",
    "unknown": "unverified", "reported": "observation_only",
}
FINDING_BUCKETS = (
    "reported_pass", "reported_not_configured", "needs_review",
    "unverified", "observation_only", "unrecognized_status",
)
OBSERVATION_BUCKETS = ("available", "unavailable", "unrecognized_status")


def parse(blob):
    def reject_constant(_):
        raise ValueError("non-finite JSON value")
    return json.loads(blob, object_pairs_hook=reject_duplicates, parse_constant=reject_constant)


def summarize(folder):
    receipt = parse(load_bytes(folder / "manifest.sha256.json"))
    if type(receipt) is not dict:
        raise ValueError("invalid receipt")
    values = {}
    for name in (AUDIT, FINDINGS):
        expected = receipt.get(name)
        if not isinstance(expected, str) or not HEX.fullmatch(expected):
            raise ValueError("missing digest")
        blob = load_bytes(folder / name)
        if not hmac.compare_digest(hashlib.sha256(blob).hexdigest(), expected):
            raise ValueError("digest mismatch")
        values[name] = parse(blob)
    return summarize_reports(values[AUDIT], values[FINDINGS])


def summarize_reports(after, envelope):
    """Normalize validated documents without emitting raw report values."""
    if type(envelope) is not dict:
        raise ValueError("invalid findings envelope")
    findings = envelope.get("findings")
    if type(after) is not dict or type(findings) is not list:
        raise ValueError("invalid report types")
    observations = after.get("observations")
    if type(observations) is not dict or not observations or not findings:
        raise ValueError("incomplete audit")
    if not all(type(row) is dict for row in [*observations.values(), *findings]):
        raise ValueError("invalid audit rows")

    counts_o = Counter()
    for row in observations.values():
        status = row.get("status")
        counts_o["available" if status == "ok" else
                 "unavailable" if status == "unavailable" else "unrecognized_status"] += 1

    counts_f = Counter()
    for row in findings:
        status = row.get("status")
        bucket = STATUSES.get(status, "unrecognized_status") if isinstance(status, str) else "unrecognized_status"
        counts_f[bucket] += 1

    return {"schema": 1, "scope": "shareable_android_audit_counts",
            "observations": {key: counts_o[key] for key in OBSERVATION_BUCKETS},
            "findings": {key: counts_f[key] for key in FINDING_BUCKETS},
            "totals": {"observations": len(observations), "findings": len(findings)}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_dir", type=Path, help="a completed authorized audit directory")
    args = parser.parse_args(argv)
    try:
        output = summarize(args.report_dir)
    except (OSError, ValueError, RecursionError):
        print("Digest unavailable: check the audit structure and both file hashes.", file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
