#!/usr/bin/env python3
"""Scaffold a new Fritzing part folder from a template.

This script copies a template part folder and updates key metadata in part.fzp.
Use --dry-run to preview changes without writing files.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
from pathlib import Path


def update_part_fzp(content: str, module_id: str, title: str, label: str, author: str) -> str:
    today: str = dt.date.today().isoformat()

    patterns: dict[str, str] = {
        r'(<module\s+moduleId=")[^"]+("\s*>)': rf"\g<1>{module_id}\g<2>",
        r"(<title>)[^<]+(</title>)": rf"\g<1>{title}\g<2>",
        r"(<label>)[^<]+(</label>)": rf"\g<1>{label}\g<2>",
        r"(<author>)[^<]+(</author>)": rf"\g<1>{author}\g<2>",
        r"(<date>)[^<]+(</date>)": rf"\g<1>{today}\g<2>",
    }

    updated: str = content
    for pattern, repl in patterns.items():
        updated, count = re.subn(pattern, repl, updated, count=1)
        if count == 0:
            raise ValueError(f"Could not update expected field using pattern: {pattern}")

    return updated


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scaffold a new Fritzing part from template")
    parser.add_argument(
        "--template-dir",
        default="templates/my_new_part",
        help=(
            "Template directory containing part.fzp and SVG files (default: templates/my_new_part)"
        ),
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        help="Destination directory for the new part scaffold",
    )
    parser.add_argument("--module-id", required=True, help="New moduleId value")
    parser.add_argument("--title", required=True, help="Part title")
    parser.add_argument("--label", required=True, help="Part label")
    parser.add_argument("--author", default="Your Name", help="Part author (default: Your Name)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing output directory")
    parser.add_argument(
        "--dry-run", action="store_true", help="Preview actions without writing files"
    )
    return parser.parse_args()


def main() -> None:
    args: argparse.Namespace = parse_args()

    template_dir: Path = Path(args.template_dir).resolve()
    output_dir: Path = Path(args.output_dir).resolve()

    if not template_dir.is_dir():
        raise SystemExit(f"Template directory not found: {template_dir}")

    if output_dir.exists() and not args.force:
        raise SystemExit(
            f"Output directory already exists: {output_dir}. Use --force to overwrite."
        )

    print(f"Template: {template_dir}")
    print(f"Output:   {output_dir}")
    print(f"moduleId: {args.module_id}")
    print(f"title:    {args.title}")
    print(f"label:    {args.label}")
    print(f"author:   {args.author}")
    print(f"dry-run:  {args.dry_run}")

    if args.dry_run:
        print("Dry-run only: no files were written.")
        return

    if output_dir.exists() and args.force:
        shutil.rmtree(output_dir)

    shutil.copytree(template_dir, output_dir)

    part_fzp: Path = output_dir / "part.fzp"
    if not part_fzp.is_file():
        raise SystemExit(f"Expected part file not found: {part_fzp}")

    original: str = part_fzp.read_text(encoding="utf-8")
    updated: str = update_part_fzp(
        original,
        module_id=args.module_id,
        title=args.title,
        label=args.label,
        author=args.author,
    )
    part_fzp.write_text(updated, encoding="utf-8")

    print("Scaffold created successfully.")
    print(f"Updated file: {part_fzp}")


if __name__ == "__main__":
    main()
