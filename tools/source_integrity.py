#!/usr/bin/env python3
"""Check every declared source against the packaged manifest."""
import hashlib
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]

def verify(root):
    manifest = json.loads((root / 'SOURCE-SHA256.json').read_text(encoding='utf-8'))
    if not isinstance(manifest, dict) or not manifest:
        raise ValueError("Manifest must contain declared source digests")
    errors = []
    for name, expected in sorted(manifest.items()):
        relative = PurePosixPath(name)
        if relative.is_absolute() or '..' in relative.parts or '\\' in name:
            errors.append(name); continue
        p = root.joinpath(*relative.parts)
        if not p.is_file() or not p.resolve().is_relative_to(root.resolve()) or hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            errors.append(name)
    return len(manifest), errors

if __name__ == '__main__':
    count, errors = verify(ROOT)
    print(f'{count - len(errors)}/{count} declared source files verified')
    for name in errors: print('Requires review:', name)
    raise SystemExit(2 if errors else 0)
