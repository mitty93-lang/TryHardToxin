#!/usr/bin/env python3
"""Classify saved qualification jobs from recorded runner and step evidence."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import json
from pathlib import Path

from audit_qualification_delivery import JOBS, entries, index, state
from check_hardening import read_object
from verify_source_preview_receipt import read_regular
from review_qualification_run_binding import HEAD_RE, valid_id


def review(doc, run, commit, attempt):
    if not valid_id(run) or not valid_id(attempt) or not HEAD_RE.fullmatch(commit):
        raise ValueError("exact run, attempt and commit required")
    jobs = entries(doc, "jobs")
    if len(jobs) != doc.get("total_count") or not jobs:
        raise ValueError("incomplete or empty job export")
    for j in jobs:
        if j.get("run_id") != run or j.get("head_sha") != commit or j.get("run_attempt") != attempt or j.get("name") not in JOBS:
            raise ValueError("foreign job row")
    results = []
    for name, j in sorted(index(jobs, JOBS).items()):
        conclusion = state(j)
        if conclusion == "success":
            continue
        steps, runner = j.get("steps"), j.get("runner_id")
        if steps is not None and (not isinstance(steps, list) or len(steps)>128 or
                                  any(not isinstance(s,dict) for s in steps)):
            raise ValueError("invalid job steps")
        counters = {s:sum(x.get("conclusion") == s for x in (steps or []))
                    for s in ("failure", "cancelled")}
        if counters["failure"]:
            basis = "failed_step_reported"
        elif counters["cancelled"]:
            basis = "cancelled_step_reported"
        elif steps:
            basis = "steps_reported_without_failure_or_cancellation"
        elif valid_id(runner):
            basis = "runner_recorded_without_step_records"
        elif steps == [] and type(runner) is int and runner == 0:
            basis = "no_runner_or_steps_recorded"
        else:
            basis = "runner_or_step_metadata_missing"
        results.append({"job":name,"job_id":j["id"],"state":conclusion,"evidence":basis,**counters})
    return {"schema":1, "run_id":run,"commit":commit,"attempt":attempt,
            "reported_jobs":len(jobs),"non_success":results,
            "root_cause_inferred":False,"production_qualified":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("jobs",type=Path)
    p.add_argument("--run-id",type=int,required=True)
    p.add_argument("--commit",required=True)
    p.add_argument("--attempt",type=int,required=True)
    a=p.parse_args()
    try:
        result=review(read_object(read_regular(a.jobs,2*1024*1024)),a.run_id,a.commit,a.attempt)
    except (OSError,ValueError,RuntimeError,RecursionError):
        p.exit(2,"Review rejected: supply the complete job export for the exact run, commit, and attempt.\n")
    print(json.dumps(result,indent=2))
    return int(bool(result["non_success"]))


if __name__=="__main__":
    raise SystemExit(main())
