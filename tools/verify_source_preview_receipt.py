#!/usr/bin/env python3
"""Bind an independently trusted release receipt and checksum row to a source ZIP."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import hashlib
import hmac
import io
import json
from pathlib import Path
import re
import shutil
import sys
import zipfile
import zlib

from audit_source_preview_changes import MAX_ARCHIVE, archive_path, check_archive
from build_source_preview import MANIFEST
from check_hardening import HEX, read_object
from review_qualification_run_binding import HEAD_RE
from source_integrity import MAX_MANIFEST, measure, parse

MAX_RECEIPT = 64 * 1024
SEMVER = re.compile(r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}")
PATH_RE = re.compile(r"source-previews/[a-z0-9][a-z0-9-]{0,90}/(TryHardToxin-[a-z0-9][a-z0-9.-]{0,115}-source-preview\.zip)")


def read_regular(path, cap):
    if path.is_symlink() or not path.is_file():
        raise ValueError("must be a regular file")
    with path.open("rb") as handle:
        raw = handle.read(cap + 1)
    if len(raw) > cap:
        raise ValueError("statement too large")
    return raw


class MaterializationError(ValueError):
    pass


def materialize(archive, declared, destination):
    """Extract verified bytes into a new directory; never applies stored file modes."""
    files = {name.casefold() for name in declared}
    directories = {}
    for name in declared:
        for parent in Path(name).parents:
            if parent == Path("."):
                continue
            key = parent.as_posix().casefold()
            if key in files or key in directories and directories[key] != parent.as_posix():
                raise ValueError("archive has ambiguous file or directory names")
            directories[key] = parent.as_posix()
    if destination.name in ("", ".", "..") or destination.parent.is_symlink():
        raise ValueError("select a new directory under an ordinary user-controlled parent")
    destination.mkdir(exist_ok=False)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        for name in sorted(declared):
            output = destination / name
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("xb") as handle, z.open(name) as member:
                shutil.copyfileobj(member, handle, length=65536)


def verify(receipt_path, receipt_sha, expected_commit, sums_path, zip_path, *, extract_to=None, accept_local_filename=False):
    if not HEX.fullmatch(receipt_sha) or not HEAD_RE.fullmatch(expected_commit):
        raise ValueError("trusted receipt hash or expected commit invalid")
    raw = read_regular(receipt_path, MAX_RECEIPT)
    if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), receipt_sha):
        raise ValueError("receipt digest mismatch")
    receipt = read_object(raw)
    source = receipt.get("source_zip")
    loc = PATH_RE.fullmatch(source) if isinstance(source, str) else None
    sha, version, count, full_size, manifest_sha = (
        receipt.get(k) for k in ("sha256", "version", "source_files", "bytes", "packaged_manifest_sha256"))
    if (receipt.get("channel") != "source-preview" or receipt.get("production_apk") is not False
            or receipt.get("artifact_commit") != expected_commit or loc is None
            or (not accept_local_filename and loc.group(1) != zip_path.name)
            or not isinstance(version, str) or not SEMVER.fullmatch(version)
            or not loc.group(1).endswith(f"-v{version}-source-preview.zip")
            or type(count) is not int or not 1 <= count <= 2048
            or type(full_size) is not int or not 0 < full_size <= MAX_ARCHIVE
            or not isinstance(sha, str) or not HEX.fullmatch(sha)
            or not isinstance(manifest_sha, str) or not HEX.fullmatch(manifest_sha)):
        raise ValueError("inconsistent receipt identity, source name or metadata")
    canonical_name = loc.group(1)
    lines = read_regular(sums_path, 512).decode("ascii").splitlines()
    # Accept the two forms emitted by standard sha256sum; this product expects one package row.
    if len(lines) != 1 or lines[0] not in (f"{sha}  {canonical_name}", f"{sha} *{canonical_name}"):
        raise ValueError("published checksum row differs")
    archive = archive_path(zip_path, sha)
    if len(archive) != full_size:
        raise ValueError("archive does not match recorded byte count")
    payloads = check_archive(archive)
    if len(payloads) != count:
        raise ValueError("source file count differs")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        if not hmac.compare_digest(hashlib.sha256(z.read(MANIFEST)).hexdigest(), manifest_sha):
            raise ValueError("packaged manifest digest differs")
    if extract_to is not None:
        try:
            materialize(archive, {*payloads, MANIFEST}, extract_to)
        except (OSError, ValueError, zipfile.BadZipFile) as exc:
            raise MaterializationError("Verified ZIP could not be unpacked. Use a new directory you control. An I/O failure can leave partial output.") from exc
    return {"schema": 1, "scope": "distributed_source_preview",
            "outcome": "verified", "artifact_commit": expected_commit, "version": version,
            "source_files_verified": count, "archive_bytes": full_size,
            "archive_sha256": sha, "packaged_manifest_sha256": manifest_sha,
            "production_qualified": False}


def trusted_inputs(root, manifest_sha, slug, version):
    if root.is_symlink() or not root.is_dir() or not HEX.fullmatch(manifest_sha):
        raise ValueError("invalid trusted checkout or manifest digest")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,90}", slug) or not SEMVER.fullmatch(version):
        raise ValueError("invalid preview slug or version")
    root = root.resolve()
    _, raw = measure(root, MANIFEST, MAX_MANIFEST, capture=True)
    if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), manifest_sha):
        raise ValueError("trusted manifest digest differs")
    index = parse(raw)
    parent = f"source-previews/{slug}"
    rel = f"{parent}/v{version}/receipt.json"
    _, data = measure(root, rel, MAX_RECEIPT, capture=True)
    digest = hashlib.sha256(data).hexdigest()
    if not hmac.compare_digest(digest, index.get(rel, "")):
        raise ValueError("receipt is missing from, or differs from, the trusted manifest")
    row = read_object(data)
    source = row.get("source_zip")
    if (row.get("version") != version or not isinstance(source,str)
            or not PATH_RE.fullmatch(source) or source.rsplit("/",1)[0] != parent or
            not isinstance(row.get("artifact_commit"),str)):
        raise ValueError("receipt does not identify the selected preview")
    sums = f"{parent}/SHA256SUMS"
    measure(root, sums, 512)
    return root/rel, digest, row["artifact_commit"], root/sums


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--receipt", type=Path)
    p.add_argument("--receipt-sha256")
    p.add_argument("--expected-commit")
    p.add_argument("--checksums", type=Path)
    p.add_argument("--archive", required=True, type=Path)
    p.add_argument("--trusted-checkout", type=Path)
    p.add_argument("--manifest-sha256")
    p.add_argument("--preview", nargs=2, metavar=("SLUG","VERSION"))
    p.add_argument("--extract-to", type=Path, help="optional new directory for verified source bytes")
    p.add_argument("--accept-local-filename", action="store_true", help="allow a browser-renamed ZIP without relaxing any byte checks")
    a = p.parse_args(argv)
    manual = (a.receipt, a.receipt_sha256, a.expected_commit, a.checksums)
    anchored = (a.trusted_checkout, a.manifest_sha256, a.preview)
    if not (all(manual) and not any(anchored) or all(anchored) and not any(manual)):
        p.error("choose all receipt arguments or all trusted checkout arguments")
    try:
        inputs = trusted_inputs(a.trusted_checkout, a.manifest_sha256, *a.preview) if all(anchored) else manual
        report = verify(*inputs, a.archive, extract_to=a.extract_to, accept_local_filename=a.accept_local_filename)
    except MaterializationError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, RecursionError, zipfile.BadZipFile,
            zlib.error, NotImplementedError):
        print("Source preview receipt could not be verified. Check the trusted inputs and select a new extraction directory.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
