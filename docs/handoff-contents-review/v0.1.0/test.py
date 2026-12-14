import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile
from review import review

h=hashlib.sha256(b"yes").hexdigest()
with TemporaryDirectory() as tmp:
    p=Path(tmp)/"a.zip"
    with zipfile.ZipFile(p,"w") as f:
        f.writestr("guide.md",b"yes")
    assert review(p,{"guide.md":h}) == dict(added=[],missing=[],changed=[],checked_members=1)
    assert review(p,{"guide.md":"0"*64})["changed"] == ["guide.md"]
    assert review(p,{"other.md":h})["added"] == ["guide.md"]
    assert review(p,{"other.md":h})["missing"] == ["other.md"]
print("Four inventory checks passed")
