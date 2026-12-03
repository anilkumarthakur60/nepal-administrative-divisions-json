#!/usr/bin/env python3
"""Validate canonical bilingual dataset, JSON schema, and generated output files."""

from __future__ import annotations

import json
import re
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

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
BAD_DEVANAGARI_SEQUENCES = (
    "\u093e\u0947",  # ा + े instead of ो
    "\u093e\u0948",  # ा + ै instead of ौ
    "\u200c",        # ZWNJ
    "\u200d",        # ZWJ
    "\ufeff",        # BOM
)

LOCAL_LEVEL_SUFFIX_PAIRS = (
    ("Sub-Metropolitan City", "उपमहानगरपालिका"),
    ("Metropolitan City", "महानगरपालिका"),
    ("Rural Municipality", "गाउँपालिका"),
    ("Municipality", "नगरपालिका"),
)


def _check_non_empty_str(value: Any, label: str, errors: list[str]) -> bool:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        errors.append(f"{label}: expected trimmed non-empty string, got {value!r}")
        return False
    return True


def _check_nepali_str(value: Any, label: str, errors: list[str]) -> bool:
    if not _check_non_empty_str(value, label, errors):
        return False
    if not DEVANAGARI_RE.search(value):
        errors.append(f"{label}: expected Devanagari characters, got {value!r}")
        return False
    for seq in BAD_DEVANAGARI_SEQUENCES:
        if seq in value:
            errors.append(f"{label}: malformed Unicode sequence in {value!r}")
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


def _check_municipality_suffix_alignment(
    name_en: str, name_np: str, label: str, errors: list[str]
) -> None:
    for en_suffix, np_suffix in LOCAL_LEVEL_SUFFIX_PAIRS:
        if name_en.endswith(en_suffix):
            if not name_np.endswith(np_suffix):
                errors.append(
                    f"{label}: {name_en!r} must end with {np_suffix!r}, got {name_np!r}"
                )
            return
    errors.append(f"{label}: unrecognized municipality suffix in {name_en!r}")


def validate_dataset(data: Any) -> tuple[dict[str, int], list[str]]:
    """Validate structure, bilingual fields, uniqueness, ward sequences, and totals."""
    errors: list[str] = []
    counts = {"provinces": 0, "districts": 0, "municipalities": 0, "wards": 0}

    if not isinstance(data, list):
        return counts, [f"root: expected array, got {type(data).__name__}"]

    seen_provinces: set[str] = set()
    seen_provinces_np: set[str] = set()
    seen_districts: set[str] = set()
    seen_districts_np: set[str] = set()

    for p_idx, province in enumerate(data):
        p_label = f"provinces[{p_idx}]"
        if not _check_exact_keys(
            province, {"name", "name_np", "districts"}, p_label, errors
        ):
            continue
        p_name = province["name"]
        p_name_np = province["name_np"]
        if _check_non_empty_str(p_name, f"{p_label}.name", errors):
            if p_name in seen_provinces:
                errors.append(f"duplicate province name: {p_name!r}")
            seen_provinces.add(p_name)
        if _check_nepali_str(p_name_np, f"{p_label}.name_np", errors):
            if p_name_np in seen_provinces_np:
                errors.append(f"duplicate province name_np: {p_name_np!r}")
            seen_provinces_np.add(p_name_np)
        counts["provinces"] += 1

        districts = province["districts"]
        if not isinstance(districts, list) or not districts:
            errors.append(f"{p_name}: expected non-empty districts array")
            continue

        for d_idx, district in enumerate(districts):
            d_label = f"{p_name}.districts[{d_idx}]"
            if not _check_exact_keys(
                district, {"name", "name_np", "municipalities"}, d_label, errors
            ):
                continue
            d_name = district["name"]
            d_name_np = district["name_np"]
            if _check_non_empty_str(d_name, f"{d_label}.name", errors):
                if d_name in seen_districts:
                    errors.append(f"duplicate district name: {d_name!r}")
                seen_districts.add(d_name)
            if _check_nepali_str(d_name_np, f"{d_label}.name_np", errors):
                if d_name_np in seen_districts_np:
                    errors.append(f"duplicate district name_np: {d_name_np!r}")
                seen_districts_np.add(d_name_np)
            counts["districts"] += 1

            municipalities = district["municipalities"]
            if not isinstance(municipalities, list) or not municipalities:
                errors.append(f"{d_name}: expected non-empty municipalities array")
                continue

            seen_munis: set[str] = set()
            seen_munis_np: set[str] = set()
            for m_idx, muni in enumerate(municipalities):
                m_label = f"{d_name}.municipalities[{m_idx}]"
                if not _check_exact_keys(
                    muni, {"name", "name_np", "wards"}, m_label, errors
                ):
                    continue
                m_name = muni["name"]
                m_name_np = muni["name_np"]
                en_ok = _check_non_empty_str(m_name, f"{m_label}.name", errors)
                np_ok = _check_nepali_str(m_name_np, f"{m_label}.name_np", errors)
                if en_ok:
                    if m_name in seen_munis:
                        errors.append(
                            f"duplicate municipality in {d_name!r}: {m_name!r}"
                        )
                    seen_munis.add(m_name)
                if np_ok:
                    if m_name_np in seen_munis_np:
                        errors.append(
                            f"duplicate municipality name_np in {d_name!r}: {m_name_np!r}"
                        )
                    seen_munis_np.add(m_name_np)
                if en_ok and np_ok:
                    _check_municipality_suffix_alignment(
                        m_name, m_name_np, m_label, errors
                    )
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
    """Ensure all generated files exist and match scripts/build.py output."""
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
        f"{counts['wards']} wards; bilingual fields, schema, and derived files verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
