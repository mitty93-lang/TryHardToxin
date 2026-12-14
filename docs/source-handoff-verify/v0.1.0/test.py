import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from check import check

with TemporaryDirectory() as temp:
    root=Path(temp)
    (root/"one").write_bytes(b"text")
    (root/"two").write_bytes(b"updated")
    h=hashlib.sha256(b"text").hexdigest()
    r=check(root,f"{h}  one\n{h}  two\n{h}  three\n")
    assert [x["state"] for x in r]==["verified","changed","missing"]
    try:
        check(root,f"{h}  ../outside\n")
    except ValueError:
        pass
    else:
        raise AssertionError("path escape accepted")
print("Verified, changed, missing, and escape checks passed")
