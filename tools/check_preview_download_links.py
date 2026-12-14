"""Reconcile public README preview download links with local immutable receipts."""
import argparse
import json
from pathlib import Path
import re
import sys

from verify_source_preview_registry import discovered
from verify_source_preview_receipt import PATH_RE
from check_hardening import read_object

GIT = 'https://github.com/mitty93-lang/TryHardToxin/blob/'
RAW = 'https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/'
COMMIT = re.compile(r'[a-f0-9]{40}')
RECEIPT_LINK = re.compile(r'\[Receipt\]\(([^)]+)\)')
LIMIT = 512000


def bounded(path):
    with path.open('rb') as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError('input exceeds size limit')
    return data


def check(root):
    receipts, _ = discovered(root)
    by_receipt = {}
    issues = []
    readme = bounded(root/'README.md').decode()
    for line in readme.splitlines():
        if not line.startswith('| '):
            continue
        matched = RECEIPT_LINK.findall(line)
        for ref in matched:
            if ref not in receipts:
                if ref.startswith('source-previews/'):
                    issues.append(f'unknown receipt: {ref}')
                continue
            by_receipt.setdefault(ref, []).append(line)
    checked = 0
    latest = re.search(r'^\*\*Latest source preview:\*\* \[[^\]]+\]\(([^)]+)\)', readme, re.M)
    if latest is None or latest[1].removesuffix('/README.md') + '/receipt.json' not in by_receipt:
        issues.append('latest preview does not point to a listed version receipt')
    for ref in sorted(receipts):
        receipt = read_object(bounded(root/ref))
        if receipt.get('channel') != 'source-preview' or 'artifact_commit' not in receipt:
            continue
        commit, archive = receipt.get('artifact_commit'), receipt.get('source_zip')
        if not isinstance(commit, str) or not COMMIT.fullmatch(commit) or not isinstance(archive, str) or not PATH_RE.fullmatch(archive):
            issues.append(f'invalid release identity: {ref}')
            continue
        rows = by_receipt.get(ref, [])
        if len(rows) != 1:
            issues.append(f'expected one README row, got {len(rows)}: {ref}')
            continue
        version = ref.rsplit('/',1)[0]
        row = rows[0]
        required = (f']({GIT}{commit}/{version}/README.md)', f'[ZIP]({RAW}{commit}/{archive})',
                    f'[Evidence]({GIT}{commit}/{version}/EVIDENCE.md)')
        if any(row.count(link) != 1 for link in required):
            issues.append(f'mismatched immutable link: {ref}')
        else:
            checked += 1
    return {'matched_rows': checked, 'issues': issues}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args=parser.parse_args()
    try:
        result=check(args.root)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f'Release index unavailable: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result['issues']))


if __name__ == '__main__':
    sys.exit(main())
