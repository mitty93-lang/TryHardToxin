"""Check the portable metadata profile of a pinned, saved source ZIP."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import zipfile

from build_source_preview import MANIFEST, MAX_ENTRIES, MAX_FILE, MAX_TOTAL, namesafe
from check_hardening import HEX, read_object

METHODS = {'stored': zipfile.ZIP_STORED, 'deflate': zipfile.ZIP_DEFLATED}
STAMP = (1980, 1, 1, 0, 0, 0)


def check(raw, mode):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if not 2 <= len(entries) <= MAX_ENTRIES+1 or archive.comment:
            raise ValueError('unexpected archive size or comment')
        expected = sorted(item.filename for item in entries)
        if [item.filename for item in entries] != expected or MANIFEST not in expected:
            raise ValueError('unexpected member ordering or missing source manifest')
        if len({name.casefold() for name in expected}) != len(expected):
            raise ValueError('duplicate or ambiguous member name')
        if sum(item.file_size for item in entries) > MAX_TOTAL:
            raise ValueError('declared data exceeds byte limit')
        for item in entries:
            if (not namesafe(item.filename) or item.create_system != 3 or
                (item.external_attr >> 16) != (stat.S_IFREG | 0o644) or
                item.date_time != STAMP or item.compress_type != METHODS[mode] or
                item.extra or item.comment or item.flag_bits or
                item.file_size > MAX_FILE):
                raise ValueError(f'member outside archive profile: {item.filename}')
        manifest = read_object(archive.read(MANIFEST))
        if set(manifest) != set(expected)-{MANIFEST}:
            raise ValueError('declared member list differs from ZIP directory')
        if any(not isinstance(v,str) or not HEX.fullmatch(v) for v in manifest.values()):
            raise ValueError('invalid source manifest digest')
        return {'mode': mode, 'regular_members': len(entries),
                'manifest_entries': len(manifest), 'fixed_timestamp': '1980-01-01T00:00:00'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zip', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--mode', choices=METHODS, required=True)
    args=parser.parse_args()
    try:
        with args.zip.open('rb') as stream:
            raw=stream.read(MAX_TOTAL+1)
        if len(raw)>MAX_TOTAL or not HEX.fullmatch(args.sha256) or hashlib.sha256(raw).hexdigest()!=args.sha256:
            raise ValueError('ZIP exceeds byte limit or trusted digest differs')
        result=check(raw,args.mode)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as exc:
        parser.exit(2,f'Source ZIP layout not verified: {exc}\n')
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
