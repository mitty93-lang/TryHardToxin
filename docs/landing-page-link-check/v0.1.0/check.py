"""Validate local references from the documentation landing page without network access."""
# SPDX-License-Identifier: MIT
import argparse
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            if a["id"] in self.ids:
                raise ValueError("repeated HTML ID")
            self.ids.add(a["id"])
        key = {"a": "href", "img": "src"}.get(tag)
        if key and key in a:
            self.links.append(a[key])


def check(root):
    root = root.resolve()
    source = root / "site/index.html"
    page = Page()
    page.feed(source.read_text(encoding="utf-8"))
    checked, external, errors = 0, 0, []
    for item in page.links:
        parts = urlsplit(item)
        if parts.scheme in ("http", "https") and parts.netloc:
            external += 1
            continue
        checked += 1
        path = unquote(parts.path, errors="strict")
        dest = (source.parent / path).resolve() if path else source
        if parts.scheme or parts.netloc or not dest.is_relative_to(root) or not dest.is_file():
            errors.append(item)
        elif parts.fragment and (dest != source or unquote(parts.fragment) not in page.ids):
            errors.append(item)
    return checked, external, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    try:
        total, external, failures = check(args.repo)
    except (ValueError, OSError) as err:
        parser.exit(2, f"Link review unavailable: {err}\n")
    print(f"{total} local references checked; {external} external links not fetched.")
    for link in failures:
        print(f"Invalid local reference: {link!r}", file=sys.stderr)
    raise SystemExit(bool(failures))
