#!/usr/bin/env python3
"""Verify source or APK against an independently trusted SHA-256 digest. No uploads."""
import argparse, hashlib, re, sys
from pathlib import Path

def verify(path, expected):
 if not re.fullmatch(r'[0-9a-fA-F]{64}',expected): raise ValueError('Expected 64 hexadecimal characters')
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()==expected.lower()
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('file');p.add_argument('sha256');a=p.parse_args()
 try: ok=verify(a.file,a.sha256)
 except (ValueError,OSError) as e: print(str(e),file=sys.stderr);sys.exit(2)
 print('SHA-256 MATCH' if ok else 'SHA-256 MISMATCH');sys.exit(0 if ok else 1)
