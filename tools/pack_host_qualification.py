"""Create a deterministic, verified archive containing only declared host evidence."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

from check_hardening import read_object
from source_integrity import measure
from verify_host_qualification import ALLOWED, MAX_LOG, MAX_REPORT, MAX_TOTAL, inspect


def pack(root, anchor=None):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected ordinary evidence directory")
    root=root.resolve()
    _, raw=measure(root,"qualification.json",MAX_REPORT,capture=True)
    report=read_object(raw)
    rows=report.get("stages")
    if not isinstance(rows,list) or len(rows)>=len(ALLOWED):
        raise ValueError("invalid stage list")
    names=["qualification.json"]
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get("log"),str) or row["log"] not in ALLOWED or row["log"] in names:
            raise ValueError("unexpected or duplicate stage log")
        names.append(row["log"])
    out=io.BytesIO()
    total=0
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as archive:
        for name in sorted(names):
            if name=="qualification.json":
                data=raw
            else:
                _, data=measure(root,name,MAX_LOG,capture=True)
            total+=len(data)
            if total>MAX_TOTAL:
                raise ValueError("evidence exceeds combined byte limit")
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            archive.writestr(info,data)
    blob=out.getvalue()
    evidence=inspect(blob,anchor)
    return blob,evidence


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--expect-manifest-sha256")
    a=p.parse_args(argv)
    if a.output.suffix.lower()!=".zip":
        p.error("output must be a new ZIP path")
    try:
        blob,evidence=pack(a.evidence,a.expect_manifest_sha256)
        with a.output.open("xb") as stream:
            stream.write(blob)
    except (OSError,ValueError,RuntimeError,RecursionError,zipfile.BadZipFile):
        print("Evidence ZIP not created or incomplete: recheck the saved records and use a new destination.",file=sys.stderr)
        return 2
    print(json.dumps({**evidence,"archive_bytes":len(blob),"archive_sha256":hashlib.sha256(blob).hexdigest()},indent=2))
    return 0 if evidence["outcome"]=="verified_pass" else 1


if __name__=="__main__":
    raise SystemExit(main())
