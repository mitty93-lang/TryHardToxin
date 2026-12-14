from pathlib import Path
from tempfile import TemporaryDirectory
from check import check

with TemporaryDirectory() as temp:
    root = Path(temp)
    site = root / "site"
    site.mkdir()
    (site / "icon.svg").write_text("<svg/>")
    (site / "index.html").write_text('<h2 id="guide">Guide</h2><a href="#guide">Skip</a>'
        '<img src="icon.svg"><a href="https://example.org">External</a>'
        '<a href="#bad">Broken section</a><a href="../../outside">Outside</a>')
    assert check(root) == (4, 1, ["#bad", "../../outside"])
print("Local links, missing anchor, external count, and root escape checked")
