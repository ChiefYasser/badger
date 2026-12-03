"""Site tests: every local file and anchor exists, and nothing is loaded from another origin.

Usage: python tests/check_site.py [site-directory]
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else "site")
MAX_BYTES = 6 * 1024 * 1024


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.anchors, self.files, self.loaded = set(), [], [], []
        self.title, self._in_title = "", False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        self._in_title = tag == "title"
        for key in ("src", "href"):
            value = a.get(key)
            if not value:
                continue
            if value.startswith("#"):
                self.anchors.append(value[1:])
            elif re.match(r"^(https?:)?//", value):
                if key == "src" or tag == "link":
                    self.loaded.append(value)
            elif not value.startswith(("data:", "mailto:")):
                self.files.append(value.split("?")[0])

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            self._in_title = False


errors = []
page = Page()
page.feed((SITE / "index.html").read_text(encoding="utf-8"))
css = (SITE / "style.css").read_text(encoding="utf-8")
scripts = "".join((SITE / name).read_text(encoding="utf-8") for name in ("app.js", "hero.js"))

if "BADGER" not in page.title:
    errors.append("the page title does not mention BADGER")
css_files = [u for u in re.findall(r'url\("([^"]+)"\)', css) if not u.startswith(("data:", "http"))]
files = page.files + css_files + re.findall(r'"(assets/[^"]+)"', scripts)
errors += [f"missing file: {f}" for f in files if not (SITE / f).is_file()]
errors += [f"broken anchor: #{a}" for a in page.anchors if a not in page.ids]
errors += [f"loaded from another origin: {u}" for u in page.loaded + re.findall(r'url\("(https?:[^"]+)"\)', css)]
total = sum(p.stat().st_size for p in SITE.rglob("*") if p.is_file())
if total > MAX_BYTES:
    errors.append(f"site weighs {total} bytes, limit {MAX_BYTES}")

# Browsers and Cloudflare keep style.css and the scripts for hours under the same address, so each
# link carries ?v=<first 8 hex of the file's SHA-256>. A changed file with an old tag is a stale page.
import hashlib
for name, tag in re.findall(r'(?:href|src)="([\w./-]+\.(?:css|js))\?v=([0-9a-f]+)"', (SITE / "index.html").read_text(encoding="utf-8")):
    digest = hashlib.sha256((SITE / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8]
    if tag != digest:
        errors.append(f"{name}?v={tag} is stale, the file's tag is now {digest}")

for error in errors:
    print("FAIL", error)
print(f"{len(files)} file references, {len(page.anchors)} anchors, {total // 1024} KB, {len(errors)} error(s)")
sys.exit(1 if errors else 0)
