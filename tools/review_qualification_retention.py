#!/usr/bin/env python3
"""Review canonical qualification artifact retention against an explicit UTC review deadline."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys

from audit_qualification_delivery import FILES, entries, index
from check_hardening import HEX
from review_qualification_run_binding import EXPECTED_REPO, HEAD_RE, PREFIX, metadata, valid_id

UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def instant(value):
    if not isinstance(value, str) or not UTC.fullmatch(value):
        raise ValueError("expected UTC seconds")
    return datetime.fromisoformat(value[:-1]).replace(tzinfo=timezone.utc)


def format_utc(value):
    return value.isoformat().replace("+00:00", "Z")


def bound_times(entry, run, head):
    run_obj, checksum, size = (entry.get(k) for k in ("workflow_run", "digest", "size_in_bytes"))
    if (not isinstance(run_obj, dict) or not isinstance(checksum, str) or not checksum.startswith("sha256:")
            or not HEX.fullmatch(checksum[7:]) or type(size) is not int or size <= 0
            or type(entry.get("expired")) is not bool):
        raise ValueError("incomplete qualification artifact metadata")
    url = PREFIX + str(entry["id"])
    if (entry.get("url") != url or entry.get("archive_download_url") != url + "/zip"
            or run_obj.get("head_branch") != "main" or run_obj.get("head_sha") != head
            or any(not valid_id(run_obj.get(k)) or run_obj[k] != v
                   for k, v in (("id", run), ("repository_id", EXPECTED_REPO), ("head_repository_id", EXPECTED_REPO)))):
        raise ValueError("foreign repository, run or commit")
    created, expires = (instant(entry.get(k)) for k in ("created_at", "expires_at"))
    if expires <= created:
        raise ValueError("impossible artifact lifetime")
    return created, expires


def review(doc, run, head, as_of, review_until, margin_hours):
    if not valid_id(run) or not HEAD_RE.fullmatch(head) or type(margin_hours) is not int or not 0 <= margin_hours <= 720:
        raise ValueError("invalid review identity or buffer")
    if review_until <= as_of:
        raise ValueError("review deadline must follow evaluation time")
    indexed = index(entries(doc, "artifacts"), FILES)
    if not indexed:
        raise ValueError("no artifact can bind the intended run")
    buffer = timedelta(hours=margin_hours)
    observed = {}
    expiration = []
    for name in FILES:
        if name not in indexed:
            observed[name] = {"status": "unrecorded"}
            continue
        item = indexed[name]
        created, expires = bound_times(item, run, head)
        if created > as_of:
            status = "not_created_as_of"
        elif item["expired"] or expires <= as_of:
            status = "expired"
        elif expires <= review_until:
            status = "expires_by_review_deadline"
        elif expires <= review_until + buffer:
            status = "within_preservation_buffer"
        else:
            status = "recorded_past_deadline"
        if status not in ("expired", "not_created_as_of"):
            expiration.append(expires)
        observed[name] = {"status": status, "created_at": format_utc(created), "expires_at": format_utc(expires),
                          "seconds_to_expiry": int((expires-as_of).total_seconds()),
                          "archive_retention_seconds": int((expires-created).total_seconds())}
    groups = ("unrecorded", "not_created_as_of", "expired", "expires_by_review_deadline",
              "within_preservation_buffer", "recorded_past_deadline")
    counts = {g: sum(r["status"] == g for r in observed.values()) for g in groups}
    return {"schema": 1, "scope": "canonical_qualification_artifact_retention_metadata",
            "run_id": run, "head_sha": head, "as_of": format_utc(as_of),
            "review_until": format_utc(review_until), "preservation_buffer_hours": margin_hours,
            "earliest_recorded_future_expiry": format_utc(min(expiration)) if expiration else None,
            "counts": counts, "artifacts": observed,
            "outcome": "recorded_past_deadline" if counts["recorded_past_deadline"] == len(FILES) else "review",
            "artifact_availability_checked": False, "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metadata", required=True, type=Path)
    p.add_argument("--run-id", required=True, type=int)
    p.add_argument("--head-sha", required=True)
    p.add_argument("--as-of", required=True)
    p.add_argument("--review-until", required=True)
    p.add_argument("--buffer-hours", type=int, default=24)
    a = p.parse_args(argv)
    try:
        result = review(metadata(a.metadata), a.run_id, a.head_sha,
                        instant(a.as_of), instant(a.review_until), a.buffer_hours)
    except (OSError, ValueError, OverflowError, RecursionError):
        print("Retention review unavailable: check the exact canonical listing and UTC review times.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(result["outcome"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
