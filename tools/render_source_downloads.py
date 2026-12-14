"""Render source-preview download instructions from checked-in release receipts."""
import argparse
from pathlib import Path
import re
import sys

from check_hardening import HEX, read_object
from verify_source_preview_registry import discovered
from verify_source_preview_receipt import MAX_RECEIPT, PATH_RE, SEMVER, read_regular

BASE = 'https://github.com/mitty93-lang/TryHardToxin/blob/'
RAW = 'https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/'
HEAD = re.compile(r'[a-f0-9]{40}')


def render(root):
    receipts, archives = discovered(root)
    lines = ['# Source preview downloads',
             '',
             'Choose a release and download its ZIP. If the browser changes the local filename, use the option in the verification recipe. '
             'Check the SHA-256 against the receipt and follow the [verification recipe](RELEASE.md#download-and-verify-source). '
             'These are source bundles, not installable APKs.',
             '',
             'The ZIP and guide links pin the release commit. The checksum and receipt links are relative to the checkout containing this index. '
             'This directory lists releases with modern receipts. [Older release links remain in the README](../README.md#published-source-previews).',
             '',
             '| Preview | ZIP | Checksum file | Receipt | Bytes | SHA-256 |',
             '| --- | --- | --- | --- | ---: | --- |']
    rows=[]
    for relative in sorted(receipts):
        row=read_object(read_regular(root/relative,MAX_RECEIPT))
        if row.get('channel')!='source-preview' or 'artifact_commit' not in row:
            continue
        parent=Path(relative).parent
        project=parent.parent.name
        version,sha,head,archive,size=(row.get(k) for k in
                                      ('version','sha256','artifact_commit','source_zip','bytes'))
        if (not isinstance(version,str) or not SEMVER.fullmatch(version) or parent.name!='v'+version
            or not isinstance(sha,str) or not HEX.fullmatch(sha)
            or not isinstance(head,str) or not HEAD.fullmatch(head)
            or not isinstance(archive,str) or not PATH_RE.fullmatch(archive)
            or archive not in archives or Path(archive).parent!=parent.parent
            or type(size) is not int or not 0<size<=128*1024*1024):
            raise ValueError(f'invalid downloadable preview receipt: {relative}')
        checksum=parent.parent/'SHA256SUMS'
        if not (root/checksum).is_file() or (root/checksum).is_symlink():
            raise ValueError(f'no usable checksum file: {checksum.as_posix()}')
        guide=f'{BASE}{head}/{parent.as_posix()}/README.md'
        rows.append(f'| [{project} v{version}]({guide}) | [ZIP]({RAW}{head}/{archive}) | '
                    f'[SHA256SUMS](../{checksum.as_posix()}) | [JSON](../{relative}) | {size:,} | `{sha}` |')
    if not rows:
        raise ValueError('no usable modern release receipts')
    lines.extend(rows)
    return '\n'.join(lines)+'\n'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    args=p.parse_args()
    try:
        text=render(args.root)
    except (OSError,ValueError,RuntimeError) as exc:
        p.exit(2,f'Download index unavailable: {exc}\n')
    sys.stdout.buffer.write(text.encode('utf-8'))


if __name__=='__main__':
    main()
