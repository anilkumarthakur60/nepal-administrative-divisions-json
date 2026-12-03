# Nepal Administrative Divisions (JSON)

A clean, validated **bilingual (English & Nepali)** JSON dataset of Nepal's administrative divisions: **7 Provinces**, **77 Districts**, **753 Municipalities (Local Levels)**, and **6,743 Wards**.

## Dataset Summary

| Province (EN) | प्रदेश (NP) | File | Districts | Municipalities | Wards |
| --- | --- | --- | ---: | ---: | ---: |
| Koshi Province | कोशी प्रदेश | [`data/by-province/koshi.json`](data/by-province/koshi.json) | 14 | 137 | 1,157 |
| Madhesh Province | मधेश प्रदेश | [`data/by-province/madhesh.json`](data/by-province/madhesh.json) | 8 | 136 | 1,271 |
| Bagmati Province | बागमती प्रदेश | [`data/by-province/bagmati.json`](data/by-province/bagmati.json) | 13 | 119 | 1,121 |
| Gandaki Province | गण्डकी प्रदेश | [`data/by-province/gandaki.json`](data/by-province/gandaki.json) | 11 | 85 | 759 |
| Lumbini Province | लुम्बिनी प्रदेश | [`data/by-province/lumbini.json`](data/by-province/lumbini.json) | 12 | 109 | 983 |
| Karnali Province | कर्णाली प्रदेश | [`data/by-province/karnali.json`](data/by-province/karnali.json) | 10 | 79 | 718 |
| Sudurpaschim Province | सुदूरपश्चिम प्रदेश | [`data/by-province/sudurpaschim.json`](data/by-province/sudurpaschim.json) | 9 | 88 | 734 |
| **Total** | **जम्मा** | [`data/nepal-locations.json`](data/nepal-locations.json) | **77** | **753** | **6,743** |

## Repository Structure

```text
nepal-administrative-divisions-json/
├── data/
│   ├── nepal-locations.json         # Canonical bilingual dataset (EN + NP, ~264 KB)
│   ├── nepal-locations.min.json     # Minified bilingual dataset (~104 KB)
│   ├── nepal-locations.en.json      # English-only dataset (~201 KB)
│   ├── nepal-locations.ne.json      # Nepali-only dataset (~222 KB)
│   └── by-province/                 # Individual bilingual province files (~26-44 KB each)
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
│   ├── build.py                     # Generates minified, EN/NE, and per-province files
│   └── validate.py                  # Validates schema, bilingual rules, counts, and outputs
├── .github/workflows/validate.yml   # CI validation workflow
├── LICENSE
└── README.md
```

## Quick Start (Zero-Install via CDN)

Use [jsDelivr](https://www.jsdelivr.com/) to fetch directly from your browser, app, or backend without cloning the repository. Pin a release tag (e.g., `@v1.0.0`) in production or use `@main` for the latest commit:

- **Full bilingual dataset (minified, recommended for production):**
  ```text
  https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/nepal-locations.min.json
  ```
- **English-only / Nepali-only:**
  ```text
  https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/nepal-locations.en.json
  https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/nepal-locations.ne.json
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

// Bilingual lookup
const bagmati = provinces.find((p) => p.name === "Bagmati Province");
console.log(bagmati.name, bagmati.name_np); // "Bagmati Province" "बागमती प्रदेश"
```

### Python

```python
import json
import urllib.request

URL = "https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/nepal-locations.min.json"

with urllib.request.urlopen(URL) as resp:
    provinces = json.load(resp)

print(provinces[0]["name"], "-", provinces[0]["name_np"])
```

### `curl`

```bash
curl -s https://cdn.jsdelivr.net/gh/anilkumarthakur60/nepal-administrative-divisions-json@main/data/by-province/koshi.json | jq '.districts[] | {name, name_np}'
```

## Data Format

`data/nepal-locations.json` is an array of province objects matching [`schema/nepal-locations.schema.json`](schema/nepal-locations.schema.json):

```json
[
  {
    "name": "Koshi Province",
    "name_np": "कोशी प्रदेश",
    "districts": [
      {
        "name": "Bhojpur",
        "name_np": "भोजपुर",
        "municipalities": [
          {
            "name": "Shadanand Municipality",
            "name_np": "षडानन्द नगरपालिका",
            "wards": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
          }
        ]
      }
    ]
  }
]
```

Each file in `data/by-province/<province>.json` contains a single bilingual province object, while `nepal-locations.en.json` and `nepal-locations.ne.json` expose a single `name` field in English or Nepali respectively.

## Development & Validation

`data/nepal-locations.json` is the single source of truth. Both `scripts/build.py` and `scripts/validate.py` use only the Python standard library (Python 3.9+):

```bash
# Regenerate minified, single-language (en/ne), and per-province JSON files
python3 scripts/build.py

# Validate structure, Devanagari encoding, suffix alignment, uniqueness, counts, and derived files
python3 scripts/validate.py
```

If `jsonschema` is installed locally, `validate.py` also validates against `schema/nepal-locations.schema.json`.

## License

Licensed under the [MIT License](LICENSE).
