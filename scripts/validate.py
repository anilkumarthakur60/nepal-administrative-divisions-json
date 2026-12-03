#!/usr/bin/env python3
"""Validate canonical dataset, JSON schema, and generated output files."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from build import (
    BY_PROVINCE_DIR,
    ROOT,
    SOURCE_FILE,
    expected_outputs,
)

SCHEMA_FILE = ROOT / "schema" / "nepal-locations.schema.json"

EXPECTED_COUNTS = {
    "provinces": 7,
    "districts": 77,
    "municipalities": 753,
    "wards": 6743,
}


def _check_non_empty_str(value: Any, label: str, errors: list[str]) -> bool:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        errors.append(f"{label}: expected trimmed non-empty string, got {value!r}")
        return False
    return True


def _check_exact_keys(
    obj: Any, required_keys: set[str], label: str, errors: list[str]
) -> bool:
    if not isinstance(obj, dict):
        errors.append(f"{label}: expected object, got {type(obj).__name__}")
        return False
    keys = set(obj.keys())
    if keys != required_keys:
        errors.append(
            f"{label}: expected keys {sorted(required_keys)}, got {sorted(keys)}"
        )
        return False
    return True


def validate_dataset(data: Any) -> tuple[dict[str, int], list[str]]:
    """Validate structure, uniqueness, ward sequences, and division counts."""
    errors: list[str] = []
    counts = {"provinces": 0, "districts": 0, "municipalities": 0, "wards": 0}

    if not isinstance(data, list):
        return counts, [f"root: expected array, got {type(data).__name__}"]

    seen_provinces: set[str] = set()
    seen_districts: set[str] = set()

    for p_idx, province in enumerate(data):
        p_label = f"provinces[{p_idx}]"
        if not _check_exact_keys(province, {"name", "districts"}, p_label, errors):
            continue
        p_name = province["name"]
        if _check_non_empty_str(p_name, f"{p_label}.name", errors):
            if p_name in seen_provinces:
                errors.append(f"duplicate province name: {p_name!r}")
            seen_provinces.add(p_name)
        counts["provinces"] += 1

        districts = province["districts"]
        if not isinstance(districts, list) or not districts:
            errors.append(f"{p_name}: expected non-empty districts array")
            continue

        for d_idx, district in enumerate(districts):
            d_label = f"{p_name}.districts[{d_idx}]"
            if not _check_exact_keys(
                district, {"name", "municipalities"}, d_label, errors
            ):
                continue
            d_name = district["name"]
            if _check_non_empty_str(d_name, f"{d_label}.name", errors):
                if d_name in seen_districts:
                    errors.append(f"duplicate district name: {d_name!r}")
                seen_districts.add(d_name)
            counts["districts"] += 1

            municipalities = district["municipalities"]
            if not isinstance(municipalities, list) or not municipalities:
                errors.append(f"{d_name}: expected non-empty municipalities array")
                continue

            seen_munis: set[str] = set()
            for m_idx, muni in enumerate(municipalities):
                m_label = f"{d_name}.municipalities[{m_idx}]"
                if not _check_exact_keys(muni, {"name", "wards"}, m_label, errors):
                    continue
                m_name = muni["name"]
                if _check_non_empty_str(m_name, f"{m_label}.name", errors):
                    if m_name in seen_munis:
                        errors.append(
                            f"duplicate municipality in {d_name!r}: {m_name!r}"
                        )
                    seen_munis.add(m_name)
                counts["municipalities"] += 1

                wards = muni["wards"]
                if not isinstance(wards, list) or not wards:
                    errors.append(f"{d_name} / {m_name}: expected non-empty wards array")
                    continue
                if any(isinstance(w, bool) or not isinstance(w, int) for w in wards):
                    errors.append(f"{d_name} / {m_name}: wards must be integers")
                    continue
                if wards != list(range(1, len(wards) + 1)):
                    errors.append(
                        f"{d_name} / {m_name}: wards must be 1..{len(wards)}, got {wards}"
                    )
                    continue
                counts["wards"] += len(wards)

    for key, expected in EXPECTED_COUNTS.items():
        if counts[key] != expected:
            errors.append(f"expected {expected} {key}, found {counts[key]}")

    return counts, errors


def validate_schema(data: Any) -> list[str]:
    """Validate that the schema file is valid JSON and optionally run jsonschema."""
    errors: list[str] = []
    try:
        schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"failed to read schema {SCHEMA_FILE.relative_to(ROOT)}: {exc}"]

    try:
        import jsonschema  # type: ignore
    except ImportError:
        return errors

    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"jsonschema validation failed: {exc.message}")
    return errors


def validate_derived_files(data: list[dict[str, Any]]) -> list[str]:
    """Ensure minified and per-province files exist and match scripts/build.py output."""
    errors: list[str] = []
    expected = expected_outputs(data)

    for path, expected_content in expected.items():
        rel = path.relative_to(ROOT)
        if not path.exists():
            errors.append(f"missing derived file {rel} (run `python3 scripts/build.py`)")
            continue
        actual_content = path.read_text(encoding="utf-8")
        if actual_content != expected_content:
            errors.append(
                f"stale derived file {rel} (run `python3 scripts/build.py`)"
            )

    expected_province_files = {p for p in expected if p.parent == BY_PROVINCE_DIR}
    if BY_PROVINCE_DIR.exists():
        for existing in BY_PROVINCE_DIR.glob("*.json"):
            if existing not in expected_province_files:
                errors.append(
                    f"unexpected file {existing.relative_to(ROOT)} (run `python3 scripts/build.py`)"
                )

    return errors


def main() -> int:
    try:
        data = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: failed to load {SOURCE_FILE.relative_to(ROOT)}: {exc}")
        return 1

    counts, errors = validate_dataset(data)
    errors.extend(validate_schema(data))
    if not errors:
        errors.extend(validate_derived_files(data))

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        "OK: "
        f"{counts['provinces']} provinces, "
        f"{counts['districts']} districts, "
        f"{counts['municipalities']} municipalities, "
        f"{counts['wards']} wards; schema and derived files verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
