from html.parser import HTMLParser
from pathlib import Path
class Guide(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.tags=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        self.tags.append((tag,a))
        if tag=="a":
            self.links.append(a)
s=Path("site/index.html").read_text()
p=Guide(); p.feed(s)
assert p.links[0]["href"]=="#guide"
assert sum(a.get("id")=="guide" for _,a in p.tags)==1
assert any(t=="h2" and a.get("id")=="guide" and a.get("tabindex")=="-1" for t,a in p.tags)
assert any(t=="img" and a.get("alt") == "" for t,a in p.tags)
assert "a:focus-visible{outline:" in s and ".skip:focus{transform:none}" in s
assert "@media(max-width:420px)" in s
print("6 static keyboard and responsive-documentation checks passed")
