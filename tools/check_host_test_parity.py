"""Compare exact test identities and outcomes in authenticated saved host runs."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile
import zlib

from verify_host_qualification import inspect, verified_bytes

CASE = re.compile(r'^(\w+) \(([\w.]+)\) \.\.\. (ok|skipped .+|expected failure|unexpected success|FAIL|ERROR)$')
SUMMARY = re.compile(r'^Ran ([1-9][0-9]*) tests? in [0-9]+(?:\.[0-9]+)?s$')


def cases(raw):
    lines = raw.decode('utf-8', errors='replace').splitlines()
    headers = [(i, int(m[1])) for i, line in enumerate(lines) if (m := SUMMARY.fullmatch(line))]
    if len(headers) != 1:
        raise ValueError('expected one unittest result summary')
    stop, count = headers[0]
    if stop+2 >= len(lines) or not re.fullmatch(r'OK(?: \(skipped=[1-9][0-9]*(?:, expected failures=[1-9][0-9]*)?\)| \(expected failures=[1-9][0-9]*\))?', lines[stop+2]):
        raise ValueError('unittest success result missing')
    found = {}
    for line in lines[:stop]:
        if (m := CASE.fullmatch(line)):
            method, key, status = m.groups()
            if not key.endswith('.'+method) or key in found or status in ('FAIL', 'ERROR', 'unexpected success'):
                raise ValueError('duplicate, ambiguous or unsuccessful testcase record')
            found[key] = 'skipped' if status.startswith('skipped ') else status
    if len(found) != count:
        raise ValueError('verbose records do not match reported count')
    assert count > 0
    skips=sum(status=='skipped' for status in found.values())
    expected=sum(status=='expected failure' for status in found.values())
    details=', '.join(f'{k}={n}' for k,n in [('skipped',skips),('expected failures',expected)] if n)
    exact='OK'+(f' ({details})' if details else '')
    if exact != lines[stop+2]:
        raise ValueError('testcase outcomes do not match overall result')
    return found


def archived(path, sha):
    raw = verified_bytes(path, sha)
    if inspect(raw)['outcome'] != 'verified_pass':
        raise ValueError('host archive is not a completed pass')
    with zipfile.ZipFile(io.BytesIO(raw)) as arc:
        return cases(arc.read('host-tests.log'))


def compare(entries):
    if not 2 <= len(entries) <= 8 or len({x[0] for x in entries}) != len(entries):
        raise ValueError('supply 2-8 uniquely labeled host archives')
    roster = {}
    for label, path, sha in entries:
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', label):
            raise ValueError('invalid host label')
        roster[label] = archived(Path(path), sha)
    first = roster[entries[0][0]]
    evidence = {}
    for label, results in roster.items():
        evidence[label] = {
            'cases': len(results),
            'roster_sha256': hashlib.sha256(json.dumps(results, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
            'missing': sorted(first.keys()-results.keys()),
            'extra': sorted(results.keys()-first.keys()),
            'outcome_drift': sorted(k for k in first.keys() & results.keys() if first[k] != results[k]),
        }
    return {'reference': entries[0][0], 'hosts': evidence,
            'parity': all(not (x['missing'] or x['extra'] or x['outcome_drift']) for x in evidence.values())}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--host', nargs=3, metavar=('LABEL','ZIP','SHA256'), action='append', required=True)
    a=p.parse_args()
    try:
        result=compare(a.host)
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error, NotImplementedError) as exc:
        p.exit(2, f'Host parity unavailable: {exc}\n')
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(not result['parity'])


if __name__ == '__main__':
    raise SystemExit(main())
