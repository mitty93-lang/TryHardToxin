#!/usr/bin/env python3
"""Review a targeted retry using two saved GitHub job lists and exact run identity."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path

from audit_qualification_delivery import JOBS, entries, index, state
from check_hardening import read_object
from verify_source_preview_receipt import read_regular
from review_qualification_run_binding import HEAD_RE, valid_id


def compare(first, retry, run, commit, attempt):
    if not valid_id(run) or not HEAD_RE.fullmatch(commit) or type(attempt) is not int or attempt != 2:
        raise ValueError("the supported baseline is original attempt 1, followed by attempt 2")
    views = []
    ids = []
    for number, doc in ((1, first), (attempt, retry)):
        rows = entries(doc, "jobs")
        if doc.get("total_count") != len(rows) or not rows:
            raise ValueError("missing or incomplete job listing")
        for job in rows:
            if (job.get("run_id") != run or job.get("head_sha") != commit or
                job.get("run_attempt") != number or job.get("name") not in JOBS):
                raise ValueError("job does not belong to the requested run, commit and attempt")
        views.append({name: state(job) for name, job in index(rows, JOBS).items()})
        ids.append({job["id"] for job in rows})
    old, new = views
    if set(old) != set(JOBS) or "pending" in old.values() or ids[0] & ids[1]:
        raise ValueError("original completed roster required; jobs may not reuse IDs")
    outstanding = [name for name in old if old[name] != "success" and new.get(name) != "success"]
    regressed = [name for name in new if old[name] == "success" and new[name] != "success"]
    return {"schema": 1, "run_id": run, "commit": commit,
            "rerun": sorted(new), "retained_previous_success": sorted(
                name for name in old if name not in new and old[name] == "success"),
            "recovered": sorted(name for name in new if old[name] != "success" and new[name] == "success"),
            "outstanding": sorted(outstanding), "regressed": sorted(regressed),
            "roster_recovered": not (outstanding or regressed),
            "workflow_conclusion_verified": False, "production_qualified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("retry", type=Path)
    parser.add_argument("--run-id", type=int, required=True)
    parser.add_argument("--commit", required=True)
    args = parser.parse_args()
    try:
        first, recent = (read_object(read_regular(path, 2*1024*1024))
                         for path in (args.original, args.retry))
        result = compare(first, recent, args.run_id, args.commit, 2)
    except (OSError, ValueError, RuntimeError, RecursionError):
        parser.exit(2, "Retry review rejected: check both complete GitHub attempt exports and exact run identity.\n")
    print(json.dumps(result, indent=2))
    return 0 if result["roster_recovered"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
