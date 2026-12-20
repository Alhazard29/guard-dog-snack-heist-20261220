#!/usr/bin/env python3
"""Publish the bundled guard-dog entry image.

The grader runs this file from a read-only location (for example
``python3 -P -s /bot/main.py``) with a writable ``/output`` directory it
may not own. So: locate ``entry.png`` relative to this file, create the
output directory with ``mkdir`` only (never chmod/chown it), copy the
image across, and make the copied file itself world-readable.
"""

import os
import shutil
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"


def bundled_image() -> Path:
    """Return the entry image that ships beside this script."""
    return Path(__file__).resolve().parent / OUTPUT_NAME


def check_source(source: Path) -> int:
    """Fail early with a clear message if the bundled image is unusable."""
    if not source.is_file():
        raise SystemExit(f"bundled image not found: {source}")
    size = source.stat().st_size
    if size <= len(PNG_SIGNATURE):
        raise SystemExit(f"bundled image is empty or truncated: {source}")
    with source.open("rb") as handle:
        if handle.read(len(PNG_SIGNATURE)) != PNG_SIGNATURE:
            raise SystemExit(f"bundled image is not a PNG: {source}")
    return size


def publish(source: Path, expected_size: int, output_dir: Path) -> Path:
    """Copy ``source`` into ``output_dir`` and verify the copy landed whole."""
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / OUTPUT_NAME
    shutil.copyfile(source, destination)
    os.chmod(destination, 0o644)
    if destination.stat().st_size != expected_size:
        raise SystemExit(
            f"copy incomplete: {destination} has "
            f"{destination.stat().st_size} bytes, expected {expected_size}"
        )
    return destination


def main() -> int:
    source = bundled_image()
    size = check_source(source)
    # OUTPUT_DIR exists only so the entry can be smoke-tested locally;
    # the grader sets nothing and gets /output.
    output_dir = Path(os.environ.get("OUTPUT_DIR") or DEFAULT_OUTPUT_DIR)
    destination = publish(source, size, output_dir)
    print(f"wrote {destination} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
