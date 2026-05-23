#!/usr/bin/env python3
"""Automate incoming Fritzing part normalization.

Repair duplicate moduleIds, validate parts, and optionally bundle them.

Typical usage:
    python scripts/automate_incoming_parts.py --incoming-dir incoming/components
    --bundle --output-dir dist/bundles
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

VIEW_IMAGE_TARGETS = {
    "breadboard.svg": "breadboard/breadboard.svg",
    "schematic.svg": "schematic/schematic.svg",
    "pcb.svg": "pcb/pcb.svg",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automate incoming Fritzing part fixes and validation"
    )
    parser.add_argument(
        "--incoming-dir", default="incoming/components", help="Incoming components root"
    )
    parser.add_argument("--output-dir", default="dist/bundles", help="Bundle output directory")
    parser.add_argument(
        "--bundle", action="store_true", help="Create .fzpz bundles after verification"
    )
    parser.add_argument(
        "--fix-duplicate-module-ids",
        action="store_true",
        help="Deterministically rotate duplicate moduleIds detected within the incoming set",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Preview changes without writing files"
    )
    return parser.parse_args()


def short_hash(value: str) -> str:
    # Deterministic short ID only; not a security boundary.
    return hashlib.md5(value.encode("utf-8"), usedforsecurity=False).hexdigest()[:8]


def find_component_dirs(incoming_dir: Path) -> list[Path]:
    if not incoming_dir.exists():
        return []
    return sorted([path for path in incoming_dir.iterdir() if path.is_dir()])


def find_single_fzp(component_dir: Path) -> Path | None:
    fzps = sorted(component_dir.glob("*.fzp"))
    if len(fzps) != 1:
        return None
    return fzps[0]


def read_file_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_file_text(path: Path, content: str, dry_run: bool) -> None:
    if dry_run:
        return
    path.write_text(content, encoding="utf-8")


def ensure_backup(path: Path, suffix: str, dry_run: bool) -> None:
    backup_path = path.with_name(path.name + suffix)
    if backup_path.exists() or dry_run:
        return
    shutil.copy2(path, backup_path)


def extract_module_id(fzp_path: Path) -> str:
    root = ET.parse(fzp_path).getroot()
    module_id = (root.get("moduleId") or "").strip()
    if module_id:
        return module_id
    node = root.find(".//moduleId")
    return node.text.strip() if (node is not None and node.text) else ""


def update_module_id_in_text(text: str, old: str, new: str) -> tuple[str, bool]:
    changed = False

    attr_pattern = re.compile(r'(moduleId\s*=\s*")' + re.escape(old) + r'(")')
    text2, attr_count = attr_pattern.subn(r"\1" + new + r"\2", text, count=1)
    if attr_count > 0:
        text = text2
        changed = True

    elem_pattern = re.compile(r"(<moduleId>\s*)" + re.escape(old) + r"(\s*</moduleId>)")
    text2, elem_count = elem_pattern.subn(r"\1" + new + r"\2", text, count=1)
    if elem_count > 0:
        text = text2
        changed = True

    return text, changed


def normalize_fzp_image_paths(component_dir: Path, fzp_path: Path, dry_run: bool) -> bool:
    text = read_file_text(fzp_path)
    changed = False

    for flat_name, target_rel in VIEW_IMAGE_TARGETS.items():
        text, view_changed = normalize_view_image_path(
            component_dir,
            text,
            flat_name,
            target_rel,
            dry_run,
        )
        changed = changed or view_changed

    if changed:
        ensure_backup(fzp_path, ".layout.bak", dry_run)
        write_file_text(fzp_path, text, dry_run)

    return changed


def normalize_view_image_path(
    component_dir: Path,
    text: str,
    flat_name: str,
    target_rel: str,
    dry_run: bool,
) -> tuple[str, bool]:
    before = f'image="{flat_name}"'
    after = f'image="{target_rel}"'

    changed = False
    if before in text:
        text = text.replace(before, after)
        changed = True

    src = component_dir / flat_name
    dst = component_dir / target_rel

    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() and not dry_run:
            shutil.move(str(src), str(dst))
        elif not dst.exists() and dry_run:
            changed = True

    return text, changed


def next_unique_module_id(old_module_id: str, used_ids: set[str]) -> str:
    base = f"m5stack_ir_{short_hash(old_module_id)}"
    version = 1
    while True:
        candidate = f"{base}_v{version}"
        if candidate not in used_ids:
            return candidate
        version += 1


def rename_fzp_for_module_id(fzp_path: Path, new_module_id: str, dry_run: bool) -> Path:
    stem = fzp_path.stem
    if stem.startswith("part."):
        new_name = f"part.{new_module_id}.fzp"
    else:
        new_name = f"{new_module_id}.fzp"

    new_path = fzp_path.with_name(new_name)
    if new_path == fzp_path:
        return fzp_path
    if not dry_run:
        os.rename(fzp_path, new_path)
    return new_path


def fix_duplicate_module_ids(
    component_fzps: list[Path], dry_run: bool
) -> list[tuple[Path, str, str, Path]]:
    module_map = build_module_map(component_fzps)

    used_ids = set(module_map.keys())
    changes: list[tuple[Path, str, str, Path]] = []

    for module_id, paths in sorted(module_map.items()):
        if len(paths) <= 1:
            continue

        for duplicate_path in paths[1:]:
            change = fix_duplicate_module_id(
                duplicate_path,
                module_id,
                used_ids,
                dry_run,
            )
            if change is not None:
                changes.append(change)

    return changes


def build_module_map(component_fzps: list[Path]) -> dict[str, list[Path]]:
    module_map: dict[str, list[Path]] = defaultdict(list)
    for fzp in component_fzps:
        module_id = extract_module_id(fzp)
        if module_id:
            module_map[module_id].append(fzp)
    return module_map


def fix_duplicate_module_id(
    duplicate_path: Path,
    module_id: str,
    used_ids: set[str],
    dry_run: bool,
) -> tuple[Path, str, str, Path] | None:
    new_module_id = next_unique_module_id(module_id, used_ids)
    used_ids.add(new_module_id)

    text = read_file_text(duplicate_path)
    updated_text, changed = update_module_id_in_text(text, module_id, new_module_id)
    if not changed:
        return None

    ensure_backup(duplicate_path, ".module_id.bak", dry_run)
    write_file_text(duplicate_path, updated_text, dry_run)
    renamed_path = rename_fzp_for_module_id(duplicate_path, new_module_id, dry_run)
    return duplicate_path, module_id, new_module_id, renamed_path


def run_verify_and_bundle(incoming_dir: Path, output_dir: Path, bundle: bool) -> int:
    cmd = [
        sys.executable,
        "scripts/verify_and_bundle_components.py",
        "--incoming-dir",
        str(incoming_dir),
    ]
    if bundle:
        cmd.extend(["--output-dir", str(output_dir), "--bundle"])

    result = subprocess.run(cmd, check=False)
    return result.returncode


def scan_components(component_dirs: list[Path], dry_run: bool) -> tuple[list[Path], int, int]:
    scanned_fzps: list[Path] = []
    normalized_count = 0
    skipped = 0

    for component_dir in component_dirs:
        fzp = find_single_fzp(component_dir)
        if fzp is None:
            skipped += 1
            print(f"SKIP: {component_dir.name} (expected exactly one root .fzp)")
            continue

        scanned_fzps.append(fzp)

        if normalize_fzp_image_paths(component_dir, fzp, dry_run):
            normalized_count += 1
            print(f"NORMALIZED: {component_dir.name}")

    return scanned_fzps, normalized_count, skipped


def maybe_fix_duplicate_module_ids(
    scanned_fzps: list[Path], should_fix_duplicate_module_ids: bool, dry_run: bool
) -> list[tuple[Path, str, str, Path]]:
    if not should_fix_duplicate_module_ids:
        return []
    return fix_duplicate_module_ids(scanned_fzps, dry_run)


def print_automation_summary(
    component_dirs: list[Path],
    scanned_fzps: list[Path],
    skipped: int,
    normalized_count: int,
    duplicate_changes: list[tuple[Path, str, str, Path]],
) -> None:
    print("\nAutomation Summary")
    print(f"Components discovered: {len(component_dirs)}")
    print(f"Components scanned:    {len(scanned_fzps)}")
    print(f"Components skipped:    {skipped}")
    print(f"Layout normalized:     {normalized_count}")
    print(f"Duplicate IDs fixed:   {len(duplicate_changes)}")


def print_duplicate_module_id_changes(duplicate_changes: list[tuple[Path, str, str, Path]]) -> None:
    if duplicate_changes:
        for old_path, old_mid, new_mid, new_path in duplicate_changes:
            print(f"MODULE ID FIX: {old_path.name} :: {old_mid} -> {new_mid}")
            if old_path != new_path:
                print(f"RENAMED: {old_path.name} -> {new_path.name}")


def main() -> int:
    args = parse_args()

    incoming_dir = Path(args.incoming_dir).resolve()
    output_dir = Path(args.output_dir).resolve()

    print(f"Incoming dir: {incoming_dir}")
    print(f"Output dir:   {output_dir}")
    print(f"Bundle:       {args.bundle}")
    print(f"Dry-run:      {args.dry_run}")
    print(f"Fix dup IDs:  {args.fix_duplicate_module_ids}")

    component_dirs = find_component_dirs(incoming_dir)
    if not component_dirs:
        print("No component folders found.")
        return 0

    scanned_fzps, normalized_count, skipped = scan_components(component_dirs, args.dry_run)
    duplicate_changes = maybe_fix_duplicate_module_ids(
        scanned_fzps,
        args.fix_duplicate_module_ids,
        args.dry_run,
    )
    print_duplicate_module_id_changes(duplicate_changes)
    print_automation_summary(
        component_dirs,
        scanned_fzps,
        skipped,
        normalized_count,
        duplicate_changes,
    )

    if args.dry_run:
        print("Dry-run mode: verification/bundling step skipped.")
        return 0

    print("\nRunning verification pipeline...")
    return run_verify_and_bundle(incoming_dir, output_dir, args.bundle)


if __name__ == "__main__":
    raise SystemExit(main())
