"""Verify an anchored saved JVM test evidence ZIP; never executes its contents."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import zipfile

LIMIT = 131072
MEMBERS = {"javac.log", "jvm.log"}


def verify(path, sha256, expected_tests):
    if not re.fullmatch(r"[0-9a-f]{64}", sha256):
        raise ValueError("expected SHA-256 must be 64 lowercase hex digits")
    if type(expected_tests) is not int or not 1 <= expected_tests <= 10000:
        raise ValueError("expected test count must be between 1 and 10000")
    with Path(path).open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT or hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError("archive size limit or SHA-256 check failed")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if len(entries) != len(MEMBERS) or {i.filename for i in entries} != MEMBERS:
            raise ValueError("unexpected or duplicate JVM evidence entries")
        if any(i.flag_bits & 1 or i.file_size > LIMIT or
               stat.S_IFMT(i.external_attr >> 16) not in (0, stat.S_IFREG)
               for i in entries):
            raise ValueError("encrypted, oversized or non-regular evidence entry")
        logs = {i.filename: archive.read(i) for i in entries}
    summary = re.fullmatch(rb"PolicyEngine: ([1-9][0-9]{0,4})/([1-9][0-9]{0,4}) synthetic tests passed\r?\n",
                           logs["jvm.log"])
    if summary is None:
        raise ValueError("JVM log lacks an exact success summary")
    passed, declared = map(int, summary.groups())
    if passed != expected_tests or declared != expected_tests:
        raise ValueError("JVM counts do not match the expected test count")
    compiler = logs["javac.log"].decode("utf-8")
    if re.search(r"(?im)^.*\berror:|^\s*[1-9][0-9]* errors?\s*$", compiler):
        raise ValueError("compiler log contains errors")
    return {"archive_sha256": sha256, "tests_passed": passed,
            "compiler_output": "recorded" if compiler else "empty",
            "log_sha256": {k: hashlib.sha256(v).hexdigest() for k, v in logs.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--expected-tests", type=int, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.archive, args.sha256, args.expected_tests), sort_keys=True))
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as exc:
        parser.exit(2, f"JVM evidence verification failed: {exc}\n")


if __name__ == "__main__":
    main()
