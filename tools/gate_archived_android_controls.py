"""Apply a caller-selected defensive control gate to three archived emulator bundles."""
# SPDX-License-Identifier: MIT
import argparse
import json
from pathlib import Path
import zipfile
import zlib

from compare_audit_controls import compare
from review_android_qualification_matrix import APIS, result_for, valid_result
from review_qualification_run_binding import bind, metadata
from check_hardening import reported_day


def select(rows, required):
    available = {r["control"]: r for r in rows}
    if not required or any(name not in available for name in required):
        raise ValueError("unknown or empty required control set")
    return [name for name in sorted(required) if available[name]["after"] != "matches"]


def gate(doc, run, head, bundles, required, floor=None):
    records = bind(doc, run, head)
    if set(bundles) != set(APIS) or len(required) != len(set(required)):
        raise ValueError("supply each emulator API and each required control only once")
    result = {}
    for api in APIS:
        archive, size, digest = bundles[api], records[api][1], records[api][2]
        if archive.stat().st_size != size or not valid_result(result_for(archive, digest), api):
            raise ValueError("archive not bound to the exact qualifying emulator API")
        r=compare(archive, True, floor, archive_sha=digest)
        result[api] = select(r["controls"],required)
    return {"run_id": run,"blocked_controls_by_api": result,
            "passed": not any(result.values()), "production_qualified": False}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metadata",type=Path,required=True)
    p.add_argument("--run-id",type=int,required=True)
    p.add_argument("--head-sha",required=True)
    p.add_argument("--bundle",nargs=2,action="append",required=True,metavar=("API","ZIP"))
    p.add_argument("--require",action="append",required=True)
    p.add_argument("--patch-floor")
    a=p.parse_args()
    try:
        bundles={api:Path(path) for api,path in a.bundle}
        floor=reported_day(a.patch_floor)
        if len(bundles)!=len(a.bundle) or (a.patch_floor is not None and floor is None):
            raise ValueError("duplicate API or invalid patch floor")
        out=gate(metadata(a.metadata),a.run_id,a.head_sha,bundles,a.require,floor)
    except (OSError,ValueError,RuntimeError,TypeError,KeyError,EOFError,zipfile.BadZipFile,zlib.error):
        p.exit(2,"Control gate rejected: confirm exact archived run, API ZIPs and control names.\n")
    print(json.dumps(out,indent=2))
    raise SystemExit(not out["passed"])
