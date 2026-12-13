#!/usr/bin/env python3
"""Verify release bytes and optionally an APK's exact trusted signer set, offline."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

HEX = re.compile(r"[0-9a-fA-F]{64}")
SIGNER = re.compile(r"Signer #([1-9][0-9]*) certificate SHA-256 digest: ([0-9a-fA-F]{64})")
SIGNER_TOTAL = re.compile(r"Number of signers: ([1-9][0-9]*)")
CHUNK = 1024 * 1024
MAX_APK = 2 * 1024 * 1024 * 1024


def canonical_digest(text):
    if not HEX.fullmatch(text):
        raise ValueError("Expected 64 hexadecimal characters")
    return text.lower()


def verify(path, expected):
    expected = canonical_digest(expected)
    h = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(CHUNK), b""):
            h.update(chunk)
    return h.hexdigest() == expected


def snapshot(path, target):
    # Open only a regular file. Run both checks against the same private bytes.
    path = Path(path)
    if not path.is_file():
        raise ValueError("APK must be a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(path, flags), "rb") as source, target.open("xb") as out:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_APK:
            raise ValueError("APK must be a regular file no larger than 2 GiB")
        h = hashlib.sha256()
        copied = 0
        for chunk in iter(lambda: source.read(CHUNK), b""):
            copied += len(chunk)
            if copied > MAX_APK:
                raise ValueError("APK exceeds the 2 GiB limit")
            h.update(chunk)
            out.write(chunk)
    return h.hexdigest()


def signer_fingerprints(output):
    count, by_number = None, {}
    for line in output.splitlines():
        total = SIGNER_TOTAL.fullmatch(line.strip())
        if total:
            if count is not None or len(total[1]) > 4:
                raise ValueError("Invalid signer count in apksigner output")
            count = int(total[1])
        signer = SIGNER.fullmatch(line.strip())
        if signer:
            if len(signer[1]) > 4:
                raise ValueError("Invalid signer index in apksigner output")
            i = int(signer[1])
            if i in by_number:
                raise ValueError("Duplicate signer in apksigner output")
            by_number[i] = signer[2].lower()
    if (count is None or count != len(by_number)
            or set(by_number) != set(range(1, count+1))
            or len(set(by_number.values())) != count):
        raise ValueError("Cannot establish exact signer set from apksigner output")
    return frozenset(by_number.values())


def verify_apk(path, expected, expected_signers, apksigner=None):
    expected = canonical_digest(expected)
    fingerprints = [canonical_digest(val) for val in expected_signers]
    if not fingerprints or len(fingerprints) != len(set(fingerprints)):
        raise ValueError("Supply one or more distinct trusted signer certificate SHA-256 fingerprints")
    required = frozenset(fingerprints)
    executable = str(Path(apksigner).resolve()) if apksigner else shutil.which("apksigner")
    with tempfile.TemporaryDirectory(prefix="tryhard-verify-") as temp:
        copy = Path(temp) / "artifact.apk"
        if snapshot(path, copy) != expected:
            return False, "SHA-256 MISMATCH"
        if not executable:
            raise ValueError("Android SDK apksigner is required for signer verification")
        cmd = [executable, "verify", "--verbose", "--print-certs", str(copy)]
        run = subprocess.run(cmd, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=120, check=False)
        if run.returncode != 0:
            return False, "APK SIGNATURE VERIFICATION FAILED"
        actual = signer_fingerprints(run.stdout)
        if actual != required:
            return False, "APK SIGNER SET MISMATCH"
        return True, "SHA-256, APK SIGNATURE AND TRUSTED SIGNER SET MATCH"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    p.add_argument("sha256", help="independently trusted artifact hash")
    p.add_argument("--apk-signer-sha256", action="append", help="trusted certificate digest; repeat for multiple signers")
    p.add_argument("--apksigner", help="trusted Android SDK apksigner launcher; defaults to PATH")
    a = p.parse_args(argv)
    if a.apksigner and not a.apk_signer_sha256:
        p.error("--apksigner requires --apk-signer-sha256")
    try:
        if a.apk_signer_sha256:
            ok, message = verify_apk(a.file, a.sha256, a.apk_signer_sha256, a.apksigner)
        else:
            ok = verify(a.file, a.sha256)
            message = "SHA-256 MATCH" if ok else "SHA-256 MISMATCH"
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(message)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
