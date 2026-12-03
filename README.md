# Nepal Administrative Divisions (JSON)

A clean, validated JSON dataset of Nepal's administrative divisions: **7 Provinces**, **77 Districts**, **753 Municipalities (Local Levels)**, and **6,743 Wards**.

## Dataset Summary

| Province | File | Districts | Municipalities | Wards |
| --- | --- | ---: | ---: | ---: |
| Koshi Province | [`data/by-province/koshi.json`](data/by-province/koshi.json) | 14 | 137 | 1,157 |
| Madhesh Province | [`data/by-province/madhesh.json`](data/by-province/madhesh.json) | 8 | 136 | 1,271 |
| Bagmati Province | [`data/by-province/bagmati.json`](data/by-province/bagmati.json) | 13 | 119 | 1,121 |
| Gandaki Province | [`data/by-province/gandaki.json`](data/by-province/gandaki.json) | 11 | 85 | 759 |
| Lumbini Province | [`data/by-province/lumbini.json`](data/by-province/lumbini.json) | 12 | 109 | 983 |
| Karnali Province | [`data/by-province/karnali.json`](data/by-province/karnali.json) | 10 | 79 | 718 |
| Sudurpaschim Province | [`data/by-province/sudurpaschim.json`](data/by-province/sudurpaschim.json) | 9 | 88 | 734 |
| **Total** | [`data/nepal-locations.json`](data/nepal-locations.json) | **77** | **753** | **6,743** |

## Repository Structure

```text
nepal-administrative-divisions-json/
├── data/
│   ├── nepal-locations.json         # Canonical formatted dataset (~201 KB)
│   ├── nepal-locations.min.json     # Minified dataset (~53 KB)
│   └── by-province/                 # Individual province files (~19-33 KB each)
│       ├── bagmati.json
│       ├── gandaki.json
│       ├── karnali.json
│       ├── koshi.json
│       ├── lumbini.json
│       ├── madhesh.json
│       └── sudurpaschim.json
├── schema/
│   └── nepal-locations.schema.json  # JSON Schema (Draft 2020-12)
├── scripts/
│   ├── build.py                     # Generates minified and per-province JSON files
│   └── validate.py                  # Validates schema, counts, uniqueness, and outputs
├── .github/workflows/validate.yml   # CI validation workflow
├── LICENSE
└── README.md
```

## Quick Start (Zero-Install via CDN)

Use [jsDelivr](https://www.jsdelivr.com/) to fetch directly from your browser, app, or backend without cloning the repository. Pin a release tag (e.g., `@v1.0.0`) in production or use `@main` for the latest commit:

- **Full dataset (minified, recommended for production):**
  ```text
  https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/nepal-locations.min.json
  ```
- **Single province (e.g., Bagmati):**
  ```text
  https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/by-province/bagmati.json
  ```
- **GitHub Raw:**
  ```text
  https://raw.githubusercontent.com/anilkumarthakur60/nepal-administrative-divisions-json/main/data/nepal-locations.min.json
  ```

### JavaScript / TypeScript

```js
const URL =
  "https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/nepal-locations.min.json";

const provinces = await fetch(URL).then((res) => res.json());

// Example: list districts in Bagmati Province
const bagmati = provinces.find((p) => p.name === "Bagmati Province");
const districts = bagmati.districts.map((d) => d.name);
```

### Python

```python
import json
import urllib.request

URL = "https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/nepal-locations.min.json"

with urllib.request.urlopen(URL) as resp:
    provinces = json.load(resp)

print(len(provinces))  # 7
```

### `curl`

```bash
curl -s https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/by-province/koshi.json | jq '.districts[].name'
```

## Data Format

`data/nepal-locations.json` is an array of province objects matching [`schema/nepal-locations.schema.json`](schema/nepal-locations.schema.json):

```json
[
  {
    "name": "Koshi Province",
    "districts": [
      {
        "name": "Bhojpur",
        "municipalities": [
          {
            "name": "Shadanand Municipality",
            "wards": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
          }
        ]
      }
    ]
  }
]
```

Each file in `data/by-province/<province>.json` contains a single province object (`{ "name": "...", "districts": [...] }`).

## Development & Validation

`data/nepal-locations.json` is the single source of truth. Both `scripts/build.py` and `scripts/validate.py` use only the Python standard library (Python 3.9+):

```bash
# Regenerate minified and per-province JSON files
python3 scripts/build.py

# Validate structure, uniqueness, ward numbering, expected totals, and derived files
python3 scripts/validate.py
```

If you also have `jsonschema` installed locally, `validate.py` automatically validates against `schema/nepal-locations.schema.json` as well.

## License

Licensed under the [MIT License](LICENSE).
