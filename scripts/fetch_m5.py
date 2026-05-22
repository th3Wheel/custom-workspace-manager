import argparse
import io
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from typing import IO, BinaryIO

REPO_URL = "https://github.com/m5stack/M5_Hardware/archive/refs/heads/master.zip"
TARGET_PREFIXES: list[str] = [
    "M5_Hardware-master/Common/Atomic_Type_A/",
    "M5_Hardware-master/Common/Module13.2/",
    "M5_Hardware-master/Common/Module_Type_A/",
]


def _resolve_destination(output_dir: Path, archive_name: str) -> Path:
    parts: list[str] = [part for part in PurePosixPath(archive_name).parts if part not in ("", ".")]
    if any(part == ".." for part in parts):
        raise ValueError(f"Refusing to extract unsafe archive path: {archive_name}")

    destination: Path = (output_dir / Path(*parts)).resolve()
    output_root: Path = output_dir.resolve()
    if destination != output_root and output_root not in destination.parents:
        raise ValueError(f"Refusing to extract outside output directory: {archive_name}")

    return destination


def fetch_m5_hardware(output_dir: Path) -> int:
    """Download selected M5Stack hardware files from GitHub repository.

    Args:
        output_dir: Directory where extracted files will be saved.

    Returns:
        Exit code: 0 for success, 1 for download error, 2 if no files matched.
    """
    print("Connecting to M5Stack Hardware Repository...")

    try:
        # Standard User-Agent prevents GitHub from returning a 403 Forbidden error
        req = urllib.request.Request(
            REPO_URL,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        )
        with urllib.request.urlopen(req, timeout=30) as response:
            zip_data = response.read()
        print("Download complete. Extracting selected hardware files...")
    except Exception as e:
        print(f"Error downloading repository: {e}", file=sys.stderr)
        return 1

    extracted_count = 0
    output_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(zip_data)) as zip_ref:
        for file_info in zip_ref.infolist():
            # Check if this file belongs to one of our target folders
            if any(file_info.filename.startswith(prefix) for prefix in TARGET_PREFIXES):
                destination: Path = _resolve_destination(output_dir, file_info.filename)
                if file_info.is_dir():
                    destination.mkdir(parents=True, exist_ok=True)
                else:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with zip_ref.open(file_info) as source, destination.open("wb") as target:
                        source_handle: IO[bytes] = source
                        target_handle: BinaryIO = target
                        shutil.copyfileobj(source_handle, target_handle)
                print(f"Extracted: {file_info.filename}")
                extracted_count += 1

    if extracted_count > 0:
        print("\nSuccess! Your M5Stack hardware files have been downloaded and extracted.")
        print(f"You can now find the extracted files under: {output_dir / 'M5_Hardware-master'}")
        return 0
    else:
        print(
            "\nNo matching files were extracted. The download succeeded, so the "
            "upstream repository layout may have changed or the target prefixes "
            "may no longer match."
        )
        return 2


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download selected folders from the M5Stack hardware repository."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "resources" / "m5_hardware",
        help="Directory where the filtered repository content will be extracted.",
    )
    args: argparse.Namespace = parser.parse_args()
    return fetch_m5_hardware(args.output_dir)


if __name__ == "__main__":
    raise SystemExit(main())
