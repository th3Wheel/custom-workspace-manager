# validate_fzp.py
# Minimal validator for a single .fzp file
# Usage: python scripts/validate_fzp.py path/to/part.fzp

import os
import sys
import xml.etree.ElementTree as ET

if len(sys.argv) < 2:
    print("Usage: python scripts/validate_fzp.py path/to/part.fzp")
    sys.exit(1)

path: str = sys.argv[1]
try:
    tree: ET.ElementTree = ET.parse(path)
except (ET.ParseError, OSError) as e:
    print("XML error:", e)
    sys.exit(1)

root: ET.Element = tree.getroot()
mid: str = (root.get("moduleId") or "").strip()
if not mid:
    elem_mid: ET.Element | None = root.find(".//moduleId")
    mid = elem_mid.text.strip() if (elem_mid is not None and elem_mid.text) else ""
if not mid:
    print("Missing moduleId (attribute or element)")
    sys.exit(2)

fname: str = os.path.splitext(os.path.basename(path))[0]
# Accept: <moduleId>, part.<moduleId> (Fritzing .fzpz standard), or generic "part"
if fname != mid and fname != f"part.{mid}" and fname != "part":
    print("Filename does not match moduleId:", fname, mid)
    sys.exit(3)

# Check SVG references in both local and standard Fritzing svg/user layout.
svgs = set()
for elem in root.iter():
    for attr in ("image", "svg", "file", "href"):
        value: str | None = elem.get(attr)
        if value and value.lower().endswith(".svg"):
            svgs.add(value)

base: str = os.path.dirname(path)
parts_root: str = os.path.dirname(base)
missing = []
for rel in sorted(svgs):
    local_path: str = os.path.join(base, rel)
    user_svg_path: str = os.path.join(parts_root, "svg", "user", rel.replace("/", os.sep))
    if not os.path.exists(local_path) and not os.path.exists(user_svg_path):
        missing.append(rel)

if missing:
    print("Missing SVG references:", ", ".join(missing))
    sys.exit(4)

print("OK: XML well formed, filename matches moduleId, and SVG references are resolvable")
