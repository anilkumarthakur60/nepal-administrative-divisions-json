#!/usr/bin/env python3
"""Build derived JSON artifacts from data/nepal-locations.json."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SOURCE_FILE = DATA_DIR / "nepal-locations.json"
MINIFIED_FILE = DATA_DIR / "nepal-locations.min.json"
BY_PROVINCE_DIR = DATA_DIR / "by-province"


def province_slug(name: str) -> str:
    """Return a clean filename slug for a province name."""
    short_name = re.sub(r"\s+province$", "", name.strip(), flags=re.IGNORECASE)
    return re.sub(r"[^a-z0-9]+", "-", short_name.lower()).strip("-")


def serialize_minified(data: Any) -> str:
    """Serialize data as compact single-line JSON."""
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def serialize_pretty(data: Any) -> str:
    """Serialize data as formatted JSON with a trailing newline."""
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def expected_outputs(data: list[dict[str, Any]]) -> dict[Path, str]:
    """Return mapping of derived output paths to their expected contents."""
    outputs: dict[Path, str] = {
        MINIFIED_FILE: serialize_minified(data),
    }
    for province in data:
        slug = province_slug(province["name"])
        outputs[BY_PROVINCE_DIR / f"{slug}.json"] = serialize_pretty(province)
    return outputs


def build() -> list[Path]:
    """Generate minified and per-province JSON files from the canonical dataset."""
    with SOURCE_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    BY_PROVINCE_DIR.mkdir(parents=True, exist_ok=True)
    outputs = expected_outputs(data)

    # Remove stale files in by-province/ that are no longer in the dataset.
    expected_province_files = {p for p in outputs if p.parent == BY_PROVINCE_DIR}
    for existing in BY_PROVINCE_DIR.glob("*.json"):
        if existing not in expected_province_files:
            existing.unlink()

    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")

    return sorted(outputs.keys())


def main() -> None:
    written = build()
    for path in written:
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
