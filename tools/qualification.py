#!/usr/bin/env python3
"""Independent host qualification tracks; always retain outcomes and diagnostics."""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def hash_log(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def checkpoint(out, records, planned, *, active=None, state="running", manifest_sha256=None):
    result = {"stages": records.copy(), "planned_stages": planned,
              "active_stage": active, "state": state,
              "all_required_pass": state == "completed" and len(records) == len(planned)
              and all(row["result"] == "pass" for row in records)}
    if manifest_sha256 is not None:
        result["source_manifest_sha256"]=manifest_sha256
    tmp = out / "qualification.tmp"
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(out / "qualification.json")
    return result


def execute(stages, out, cwd=ROOT, runner=subprocess.run, *, env=None, manifest_sha256=None):
    """Stages are trusted local argv lists, never instructions from threat feeds."""
    if manifest_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}",manifest_sha256):
        raise ValueError("invalid source manifest digest")
    stages = tuple(stages)
    names = [name for name, _, _ in stages]
    if (not names or any(not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", name)
                         or re.fullmatch(r"con|prn|aux|nul|com[1-9]|lpt[1-9]", name) for name in names)
            or len(set(names)) != len(names)):
        raise ValueError("expected unique portable qualification stage names")
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    records = []
    checkpoint(out, records, names, manifest_sha256=manifest_sha256)
    for name, argv, timeout in stages:
        checkpoint(out, records, names, active=name, manifest_sha256=manifest_sha256)
        log = out / (name + ".log")
        row = {"stage": name, "result": "incomplete", "exit_code": None}
        interrupted = False
        try:
            with log.open("xb") as stream:
                result = runner(argv, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT,
                                timeout=timeout, check=False, env=env)
                row.update(exit_code=result.returncode,
                           result="pass" if result.returncode == 0 else "needs_rework")
        except (OSError, subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
            interrupted = isinstance(exc, KeyboardInterrupt)
            with log.open("ab") as stream:
                stream.write(("\nExecution status: " + type(exc).__name__ + "\n").encode())
            row["reason"] = type(exc).__name__
        row["log"] = log.name
        row["sha256"] = hash_log(log)
        records.append(row)
        if interrupted:
            return checkpoint(out, records, names, state="interrupted", manifest_sha256=manifest_sha256)
        if len(records) == len(stages):
            return checkpoint(out, records, names, state="completed", manifest_sha256=manifest_sha256)
        checkpoint(out, records, names, manifest_sha256=manifest_sha256)
    raise AssertionError("nonempty qualification plan did not complete")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, default=ROOT / 'qualification-results' /
                   dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    p.add_argument('--manifest-sha256', help='independently trusted source manifest digest; preflight before executing stages')
    a = p.parse_args()
    if a.manifest_sha256 is not None:
        if a.out.resolve().is_relative_to(ROOT.resolve()):
            print('Host qualification not started: select an evidence folder outside the source tree.',file=sys.stderr)
            return 2
        try:
            if __package__:
                from .source_integrity import inspect
            else:
                from source_integrity import inspect
            verified=inspect(ROOT,a.manifest_sha256,strict_tree=True)
        except (OSError,ValueError,RuntimeError,RecursionError):
            print('Host qualification not started: the source manifest could not be verified.',file=sys.stderr)
            return 2
        if verified['outcome'] != 'verified':
            print('Host qualification not started: source differs from its trusted manifest.',file=sys.stderr)
            return 2
    py = sys.executable
    stages = [('host-tests', [py, '-m', 'unittest', 'discover', '-s', 'tests', '-v'], 600),
              ('compile', [py, '-m', 'compileall', '-q', 'tryhardtoxin.py', 'autonomous.py',
                           'drift.py', 'threat_catalog.py', 'intel_index.py', 'acceptance.py', 'tools', 'tests'], 120),
              ('catalog', [py, 'acceptance.py'], 60),
              ('requirements-traceability', [py, 'tools/check_requirements.py'], 60),
              ('source-integrity', [py, 'tools/source_integrity.py'], 60)]
    if a.manifest_sha256 is not None:
        stages[-1][1].extend(['--manifest-sha256',a.manifest_sha256,'--strict-tree'])
    # Compilation still runs, but intermediate bytecode stays out of the source and evidence directories.
    with tempfile.TemporaryDirectory(prefix="tht-python-cache-") as cache:
        env=os.environ.copy()
        env["PYTHONPYCACHEPREFIX"]=cache
        result=execute(stages,a.out,env=env,**({"manifest_sha256":a.manifest_sha256} if a.manifest_sha256 else {}))
    for row in result['stages']:
        print(row['stage'] + ': ' + row['result'])
    print('Evidence:', a.out)
    if result["state"] == "interrupted":
        return 130
    return 0 if result["all_required_pass"] else 2


if __name__ == '__main__':
    raise SystemExit(main())
