#!/usr/bin/env python3
"""Reconcile independent qualification job, artifact and aggregate evidence offline."""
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
from review_qualification_run_binding import EXPECTED_REPO, HEAD_RE, PREFIX, metadata, valid_id

HOSTS = ("ubuntu-latest", "macos-latest", "windows-latest")
TRACKS = {"HOST": tuple(f"host ({os})" for os in HOSTS), "JVM": ("jvm",), "BUILD": ("mobile_build",),
          "EMULATOR": tuple(f"emulator ({api})" for api in ("35", "36", "37.2"))}
JOBS = tuple(x for row in TRACKS.values() for x in row) + ("aggregate",)
FILES = tuple(f"host-evidence-{os}" for os in HOSTS) + ("jvm-evidence", "emulator-apks",
         "debug-apk-not-production", "emulator-evidence-35", "emulator-evidence-36",
         "emulator-evidence-37.2", "qualification-summary")
WORKFLOW_ID = 451934881
BASE = "https://api.github.com/repos/mitty93-lang/TryHardToxin/actions/runs/"
STATES = {"success", "failure", "cancelled", "skipped", "neutral", "timed_out", "action_required",
          "stale", "startup_failure"}


def state(item):
    status, conclusion = item.get("status"), item.get("conclusion")
    if status == "completed" and isinstance(conclusion, str) and conclusion in STATES:
        return conclusion
    if status in ("queued", "in_progress", "waiting", "pending", "requested") and conclusion is None:
        return "pending"
    raise ValueError("unsupported workflow state")


def entries(doc, key):
    rows, total = doc.get(key), doc.get("total_count")
    if not isinstance(rows, list) or len(rows) > 256 or (total is not None and
            (type(total) is not int or total != len(rows))):
        raise ValueError("incomplete metadata listing")
    if not all(isinstance(row, dict) for row in rows):
        raise ValueError("invalid metadata row")
    return rows


def index(rows, scope):
    names, ids = {}, set()
    for row in rows:
        identifier, name = row.get("id"), row.get("name")
        if not valid_id(identifier) or identifier in ids or not isinstance(name, str):
            raise ValueError("duplicate or missing object identity")
        ids.add(identifier)
        if name in scope:
            if name in names:
                raise ValueError("duplicate expected scope")
            names[name] = row
    return names


def aggregate(path, sha, size):
    if path.is_symlink() or not path.is_file() or not 0 < size <= 128 * 1024:
        raise ValueError("unexpected aggregate archive")
    with path.open("rb") as f:
        data = f.read(size + 1)
    if len(data) != size or not hmac.compare_digest(hashlib.sha256(data).hexdigest(), sha):
        raise ValueError("aggregate archive does not match official metadata")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        rows = archive.infolist()
        if len(rows) != 1:
            raise ValueError("unexpected aggregate members")
        row = rows[0]
        if (row.filename != "tracks.json" or row.file_size > 16384 or row.flag_bits & 1
                or stat.S_IFMT(row.external_attr >> 16) not in (0, stat.S_IFREG)):
            raise ValueError("unexpected tracks document")
        with archive.open(row) as source:
            if len(blob := source.read(16385)) > 16384:
                raise ValueError("oversize tracks document")
    report = read_object(blob)
    tracks = report.get("tracks")
    if (not isinstance(tracks, dict) or set(tracks) != set(TRACKS)
            or any(not isinstance(s, str) or s not in STATES for s in tracks.values())
            or report.get("engineering_checks_passed") is not all(s == "success" for s in tracks.values())
            or report.get("production_qualified") is not False):
        raise ValueError("inconsistent aggregate report")
    return tracks


def inspect_jobs(run_doc, jobs_doc, run):
    if (not valid_id(run) or not valid_id(run_doc.get("id"))
            or run_doc["id"] != run or run_doc.get("workflow_id") != WORKFLOW_ID
            or run_doc.get("name") != "Qualification" or run_doc.get("jobs_url") != BASE+f"{run}/jobs"):
        raise ValueError("wrong canonical workflow identity")
    reported=state(run_doc)
    rows=entries(jobs_doc,"jobs")
    if any(not valid_id(row.get("run_id")) or row["run_id"]!=run for row in rows):
        raise ValueError("foreign qualification job")
    named=index(rows,JOBS)
    statuses={name:state(named[name]) if name in named else "unreported" for name in JOBS}
    retry=sorted(n for n,s in statuses.items() if s in {"failure","cancelled","timed_out","startup_failure"})
    pending=sorted(n for n,s in statuses.items() if s=="pending")
    missing=sorted(n for n,s in statuses.items() if s=="unreported")
    healthy=reported=="success" and all(s=="success" for s in statuses.values())
    return {"schema":1,"scope":"canonical_qualification_job_roster_only",
            "run_id":run,"workflow_state":reported,"jobs":statuses,
            "retry_candidates":retry,"pending_jobs":pending,"unreported_jobs":missing,
            "artifact_bytes_verified":False,"production_qualified":False,
            "outcome":"job_roster_matches" if healthy else "review"}


def audit(run_doc, jobs_doc, artifacts_doc, run, head, summary):
    if (not valid_id(run) or not HEAD_RE.fullmatch(head) or not valid_id(run_doc.get("id"))
            or run_doc["id"] != run or run_doc.get("workflow_id") != WORKFLOW_ID
            or run_doc.get("name") != "Qualification" or run_doc.get("jobs_url") != BASE + f"{run}/jobs"):
        raise ValueError("wrong canonical workflow identity")
    if any(key in run_doc and run_doc[key] != val for key, val in
           (("head_sha", head), ("head_branch", "main"), ("event", "push"))):
        raise ValueError("run commit, branch or event mismatch")
    job_rows = entries(jobs_doc, "jobs")
    for row in job_rows:
        if (not valid_id(row.get("run_id")) or row["run_id"] != run or
                ("head_sha" in row and row["head_sha"] != head)):
            raise ValueError("foreign qualification job")
    jobs = index(job_rows, JOBS)
    artifacts_rows = entries(artifacts_doc, "artifacts")
    artifacts = index(artifacts_rows, FILES)
    # Fail closed rather than converting an absent whole artifact listing into a report for an unbound commit.
    if not artifacts:
        raise ValueError("intended commit cannot be bound without a qualification artifact")
    files, hashes = {}, set()
    for name, a in artifacts.items():
        arun, raw_digest, size = a.get("workflow_run"), a.get("digest"), a.get("size_in_bytes")
        url = PREFIX + str(a["id"])
        if (not isinstance(arun, dict) or any(not valid_id(arun.get(k)) or arun[k] != v
                for k, v in (("id", run), ("repository_id", EXPECTED_REPO), ("head_repository_id", EXPECTED_REPO)))
                or arun.get("head_branch") != "main" or arun.get("head_sha") != head
                or a.get("url") != url or a.get("archive_download_url") != url + "/zip"
                or not isinstance(raw_digest, str) or not raw_digest.startswith("sha256:")
                or not HEX.fullmatch(raw_digest[7:]) or raw_digest in hashes
                or type(size) is not int or not 0 < size <= 2**31 - 1 or type(a.get("expired")) is not bool):
            raise ValueError("artifact identity, commit or digest differs")
        hashes.add(raw_digest)
        files[name] = "expired" if a["expired"] else "listed"
    reported = {}
    if summary is not None:
        row = artifacts.get("qualification-summary")
        if not row:
            raise ValueError("summary archive was supplied without trusted metadata")
        reported = aggregate(summary, row["digest"][7:], row["size_in_bytes"])
    job_states = {k: state(jobs[k]) if k in jobs else "unrecorded" for k in JOBS}
    track_matches = {track: (record == "success") == all(job_states[j] == "success" for j in TRACKS[track])
                     for track, record in reported.items()}
    artifact_states = {k: files.get(k, "unrecorded") for k in FILES}
    run_state = state(run_doc)
    ready = (run_state == "success" and all(v == "success" for v in job_states.values())
             and all(v == "listed" for v in artifact_states.values())
             and len(reported) == len(TRACKS) and all(track_matches.values()))
    return {"schema": 1, "run": run, "head_sha": head, "scope": "qualification_delivery_metadata_and_aggregate",
            "run_status": run_state, "jobs": job_states, "artifacts": artifact_states,
            "aggregate_tracks": reported, "aggregate_matches_jobs": track_matches,
            "verified_artifact_zip_count": int(summary is not None),
            "outcome": "delivery_record_matches" if ready else "review",
            "production_qualified": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "jobs"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--artifacts", type=Path)
    p.add_argument("--jobs-only", action="store_true", help="inspect saved canonical job status without verifying artifact bytes")
    p.add_argument("--run-id", required=True, type=int)
    p.add_argument("--head-sha")
    p.add_argument("--summary-zip", type=Path)
    args = p.parse_args(argv)
    if args.jobs_only and (args.artifacts or args.head_sha or args.summary_zip):
        p.error("--jobs-only does not accept artifact or commit verification inputs")
    if not args.jobs_only and not (args.artifacts and args.head_sha):
        p.error("full audit requires --artifacts and --head-sha")
    try:
        if args.jobs_only:
            result=inspect_jobs(metadata(args.run),metadata(args.jobs),args.run_id)
        else:
            result = audit(metadata(args.run), metadata(args.jobs), metadata(args.artifacts),
                           args.run_id, args.head_sha, args.summary_zip)
    except (OSError, ValueError, KeyError, EOFError, zipfile.BadZipFile, RuntimeError,
            RecursionError, zlib.error, NotImplementedError):
        print("Delivery audit unavailable: check canonical run records and the original aggregate ZIP.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(result["outcome"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
