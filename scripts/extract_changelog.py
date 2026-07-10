#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ixunfei_docx_writer.release_notes import extract_version_section  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract one release section from CHANGELOG.md."
    )
    parser.add_argument("version")
    parser.add_argument("changelog", nargs="?", default="CHANGELOG.md")
    args = parser.parse_args()

    markdown = Path(args.changelog).read_text(encoding="utf-8")
    print(extract_version_section(markdown, args.version))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
