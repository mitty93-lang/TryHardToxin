#!/usr/bin/env python3
"""Independent host qualification tracks; always retain outcomes and diagnostics."""
import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def execute(stages, out, cwd=ROOT, runner=subprocess.run):
    """Stages are trusted local argv lists, never instructions from threat feeds."""
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    records = []
    for name, argv, timeout in stages:
        log = out / (name + '.log')
        row = {'stage': name, 'result': 'incomplete', 'exit_code': None}
        try:
            with log.open('wb') as stream:
                result = runner(argv, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT,
                                timeout=timeout, check=False)
                row.update(exit_code=result.returncode,
                           result='pass' if result.returncode == 0 else 'needs_rework')
        except (OSError, subprocess.TimeoutExpired) as exc:
            with log.open('ab') as stream:
                stream.write(('\nExecution status: ' + type(exc).__name__ + '\n').encode())
            row['reason'] = type(exc).__name__
        row['log'] = log.name
        row['sha256'] = hashlib.sha256(log.read_bytes()).hexdigest()
        records.append(row)
        # Persist after every stage, not only on the successful path.
        result = {'stages': records, 'all_required_pass': len(records) == len(stages)
                  and all(x['result'] == 'pass' for x in records)}
        tmp = out / 'qualification.tmp'
        tmp.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        tmp.replace(out / 'qualification.json')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, default=ROOT / 'qualification-results' /
                   dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    a = p.parse_args()
    py = sys.executable
    stages = [('host-tests', [py, '-m', 'unittest', 'discover', '-s', 'tests', '-v'], 600),
              ('compile', [py, '-m', 'compileall', '-q', 'tryhardtoxin.py', 'autonomous.py',
                           'drift.py', 'threat_catalog.py', 'intel_index.py', 'acceptance.py', 'tools', 'tests'], 120),
              ('catalog', [py, 'acceptance.py'], 60),
              ('requirements-traceability', [py, 'tools/check_requirements.py'], 60),
              ('source-integrity', [py, 'tools/source_integrity.py'], 60)]
    result = execute(stages, a.out)
    for row in result['stages']:
        print(row['stage'] + ': ' + row['result'])
    print('Evidence:', a.out)
    return 0 if result['all_required_pass'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
