"""Check or copy the canonical Travel Companion UI kit into a private site."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Existing handbook site directory")
    parser.add_argument("--check", action="store_true", help="Exit nonzero if the site differs")
    args = parser.parse_args()
    css = (Path(__file__).resolve().parent.parent / "assets/tc-components.css").read_bytes()
    index = args.site / "index.html"
    if not index.is_file():
        parser.error("site must contain index.html")
    html = index.read_text(encoding="utf-8")
    ref = 'href="tc-components.css?v=' + sha256(css).hexdigest()[:8] + '"'
    new, count = re.subn(r'href="tc-components\.css(?:\?v=[a-zA-Z0-9]+)?"', ref, html)
    if count != 1:
        parser.error("add one tc-components.css stylesheet link to index.html before using sync")
    target = args.site / "tc-components.css"
    matches = target.is_file() and target.read_bytes() == css and html == new
    if args.check:
        print("UI kit matches" if matches else "UI kit differs; run sync without --check")
        return 0 if matches else 1
    if not matches:
        target.write_bytes(css)
        index.write_text(new, encoding="utf-8")
    print("UI kit matches")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
