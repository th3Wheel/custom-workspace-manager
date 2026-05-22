#!/usr/bin/env python3
"""Verify and optionally bundle incoming custom Fritzing components.

Drop component folders under incoming/components, then run this script.
A valid component folder should contain exactly one .fzp file at folder root.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Verify and bundle incoming Fritzing components")
    parser.add_argument(
        "--incoming-dir",
        default="incoming/components",
        help="Folder containing per-component subfolders (default: incoming/components)",
    )
    parser.add_argument(
        "--output-dir",
        default="dist/bundles",
        help="Output folder for .fzpz bundles (default: dist/bundles)",
    )
    parser.add_argument(
        "--bundle",
        action="store_true",
        help="Create .fzpz archives for components that pass verification",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without writing archives",
    )
    return parser.parse_args()


def find_component_folders(incoming_dir: Path) -> list[Path]:
    if not incoming_dir.exists():
        return []
    return sorted([p for p in incoming_dir.iterdir() if p.is_dir()])


def find_single_fzp(component_dir: Path) -> Path:
    fzps: list[Path] = sorted(component_dir.glob("*.fzp"))
    if len(fzps) != 1:
        raise ValueError(f"Expected exactly one .fzp in {component_dir}, found {len(fzps)}")
    return fzps[0]


def validate_with_existing_script(fzp_path: Path) -> tuple[bool, str]:
    cmd: list[str] = [sys.executable, "scripts/validate_fzp.py", str(fzp_path)]
    result: subprocess.CompletedProcess[str] = subprocess.run(
        cmd, capture_output=True, text=True, check=False
    )
    message: str = (result.stdout or result.stderr).strip()
    return (result.returncode == 0, message)


def read_module_id(fzp_path: Path) -> str:
    root: ET.Element = ET.parse(fzp_path).getroot()
    mid: str = (root.get("moduleId") or "").strip()
    if mid:
        return mid
    elem_mid: ET.Element | None = root.find(".//moduleId")
    return elem_mid.text.strip() if (elem_mid is not None and elem_mid.text) else fzp_path.stem


def create_bundle(component_dir: Path, output_dir: Path, bundle_name: str, dry_run: bool) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    archive_path: Path = output_dir / f"{bundle_name}.fzpz"

    if dry_run:
        return archive_path

    with ZipFile(archive_path, "w", compression=ZIP_DEFLATED) as archive:
        for file_path in sorted(component_dir.rglob("*")):
            if file_path.is_file():
                archive.write(file_path, arcname=str(file_path.relative_to(component_dir)))
    return archive_path


def main() -> int:
    args: argparse.Namespace = parse_args()

    incoming_dir: Path = Path(args.incoming_dir).resolve()
    output_dir: Path = Path(args.output_dir).resolve()

    print(f"Incoming dir: {incoming_dir}")
    print(f"Output dir:   {output_dir}")
    print(f"Bundle:       {args.bundle}")
    print(f"Dry-run:      {args.dry_run}")

    component_dirs: list[Path] = find_component_folders(incoming_dir)
    if not component_dirs:
        print("No component folders found.")
        return 0

    failures = 0
    bundled = 0

    for component_dir in component_dirs:
        print(f"\n== {component_dir.name} ==")
        try:
            fzp_path: Path = find_single_fzp(component_dir)
        except ValueError as exc:
            print(f"ERROR: {exc}")
            failures += 1
            continue

        ok, message = validate_with_existing_script(fzp_path)
        if not ok:
            print("VERIFY: FAIL")
            print(message)
            failures += 1
            continue

        print("VERIFY: PASS")
        print(message)

        if args.bundle:
            module_id: str = read_module_id(fzp_path)
            archive_path: Path = create_bundle(component_dir, output_dir, module_id, args.dry_run)
            action: str = "BUNDLE: PLAN" if args.dry_run else "BUNDLE: CREATED"
            print(f"{action} {archive_path}")
            bundled += 1

    print("\nSummary")
    print(f"Components checked: {len(component_dirs)}")
    print(f"Failures:           {failures}")
    if args.bundle:
        print(f"Bundles:            {bundled}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
