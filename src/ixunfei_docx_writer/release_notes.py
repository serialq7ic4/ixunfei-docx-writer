from __future__ import annotations

import re


def extract_version_section(markdown: str, version: str) -> str:
    normalized = version.strip().removeprefix("v").removeprefix("V")
    heading = re.compile(
        rf"^##\s+v?{re.escape(normalized)}(?:\s+-[^\n]*)?\s*$",
        re.IGNORECASE | re.MULTILINE,
    )
    match = heading.search(markdown)
    if match is None:
        raise ValueError(f"version section not found: {normalized}")

    start = match.end()
    next_heading = re.search(r"^##\s+", markdown[start:], re.MULTILINE)
    end = start + next_heading.start() if next_heading else len(markdown)
    section = markdown[start:end].strip()
    if not section:
        raise ValueError(f"version section is empty: {normalized}")
    return section
