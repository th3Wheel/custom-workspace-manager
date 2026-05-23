# scripts/fix_and_validate_fritzing.py
# Cross-platform script to replace duplicated moduleId deterministically and
# validate the part.
# Usage:
#   python scripts/fix_and_validate_fritzing.py --parts-root "/path/to/parts"
#   --target "M5StackIR_..._3.fzp" [--dry-run]

import argparse
import hashlib
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from typing import Any, Literal

ValidationResult = (
    tuple[Literal[False], str]
    | tuple[Literal[False], Literal["Missing moduleId element"]]
    | tuple[Literal[True], Literal["OK"]]
)


def short_hash(s) -> str:
    return hashlib.md5(s.encode("utf-8")).hexdigest()[:8]


def find_fzp_files(root):
    for dirpath, _, files in os.walk(root):
        for f in files:
            if f.lower().endswith(".fzp"):
                yield os.path.join(dirpath, f)


def read_module_id(path) -> str | Any | None:
    txt: str = open(path, "r", encoding="utf-8").read()
    try:
        root: ET.Element = ET.fromstring(txt)
        mid_attr: str = (root.get("moduleId") or "").strip()
        if mid_attr:
            return mid_attr
    except ET.ParseError:
        # Fall through to regex-based lookup for malformed XML files.
        pass
    m: re.Match[str] | None = re.search(r"<moduleId>\s*([^<]+)\s*</moduleId>", txt)
    return m.group(1).strip() if m else None


def replace_module_id_in_file(path, old, new, backup=True) -> bool:
    txt: str = open(path, "r", encoding="utf-8").read()
    if old not in txt:
        return False
    if backup:
        shutil.copy2(path, path + ".bak")
    txt2: str = txt.replace(old, new)
    open(path, "w", encoding="utf-8").write(txt2)
    return True


def validate_fzp(path) -> ValidationResult:
    try:
        tree: ET.ElementTree = ET.parse(path)
    except (ET.ParseError, OSError) as e:
        return False, f"XML parse error: {e}"
    root: ET.Element = tree.getroot()
    mid: str = (root.get("moduleId") or "").strip()
    if not mid:
        mid_elem: ET.Element | None = root.find(".//moduleId")
        if mid_elem is None or not mid_elem.text:
            return False, "Missing moduleId element"
        mid = mid_elem.text.strip()
    filename = os.path.splitext(os.path.basename(path))[0]
    if filename != mid and filename != f"part.{mid}" and filename != "part":
        return False, f"Filename '{filename}' does not match moduleId '{mid}'"
    svgs = set()
    for elem in root.iter():
        for attr in ("image", "svg", "file", "href"):
            v: str | None = elem.get(attr)
            if v and v.lower().endswith(".svg"):
                svgs.add(v)
    missing = []
    base = os.path.dirname(path)
    for s in svgs:
        p = os.path.join(base, s)
        if not os.path.exists(p):
            missing.append(s)
    if missing:
        return False, f"Missing SVGs: {missing}"
    return True, "OK"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts-root", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args: argparse.Namespace = ap.parse_args()

    parts_root = args.parts_root
    target_name = args.target

    target_path = None
    for p in find_fzp_files(parts_root):
        if os.path.basename(p) == target_name:
            target_path = p
            break
    if not target_path:
        for p in find_fzp_files(parts_root):
            mid: str | Any | None = read_module_id(p)
            if mid == os.path.splitext(target_name)[0]:
                target_path = p
                break
    if not target_path:
        print("Target .fzp not found. Exiting.")
        sys.exit(1)

    print("Target found:", target_path)
    current_mid: str | Any | None = read_module_id(target_path)
    if not current_mid:
        print("No moduleId found in target. Exiting.")
        sys.exit(1)
    print("Current moduleId:", current_mid)
    new_mid: str = f"m5stack_ir_{short_hash(current_mid)}_v1"
    print("New moduleId:", new_mid)

    duplicates = []
    for p in find_fzp_files(parts_root):
        mid: str | Any | None = read_module_id(p)
        if mid == current_mid:
            duplicates.append(p)
    print(f"Found {len(duplicates)} files with the old moduleId:")
    for d in duplicates:
        print(" -", d)

    if args.dry_run:
        print("Dry run complete. No changes made.")
        return

    replace_module_id_in_file(target_path, current_mid, new_mid, backup=True)
    dirpath = os.path.dirname(target_path)
    old_stem: str = os.path.splitext(os.path.basename(target_path))[0]
    if old_stem.startswith("part."):
        new_filename: str = f"part.{new_mid}.fzp"
    else:
        new_filename = new_mid + ".fzp"
    new_path: str = os.path.join(dirpath, new_filename)
    os.rename(target_path, new_path)
    print("Replaced moduleId and renamed file to", new_path)

    for p in find_fzp_files(parts_root):
        replace_module_id_in_file(p, current_mid, new_mid, backup=True)

    ok, msg = validate_fzp(new_path)
    print("Validation result:", ok, msg)
    if not ok:
        print("Please inspect the .bak files to restore if needed.")


if __name__ == "__main__":
    main()
