# Data schema

All files are UTF-8 CSV with a header row. Run `python3 tools/validate.py` to check them.

## `sectors.csv`

| Column | Rules |
|---|---|
| `name` | unique sector name |
| `color` | hex colour such as `#2a6fdb`, used by the app |

## `companies.csv`

| Column | Rules |
|---|---|
| `id` | unique, uppercase letters, digits or underscore |
| `name` | display name |
| `kind` | `company` (one legal entity) or `group` (an aggregate such as a market or a set of companies) |
| `sector` | must exist in `sectors.csv` |
| `country` | country of the company. `India` means domestic. Anything else is shown as foreign in the app. |
| `nse_symbol` | optional NSE ticker, only if certain |

## `links.csv`

One row means: **`to` depends on `from`**.

| Column | Rules |
|---|---|
| `from` | company id being depended on |
| `to` | company id that depends on it. Must differ from `from`. Each pair appears once. |
| `strength` | 1 weak, 2 medium, 3 strong (see CONTRIBUTING.md) |
| `reason` | required short description |
| `source_url` | `http(s)` link, required when `status` is `verified` |
| `source_date` | `YYYY`, `YYYY-MM` or `YYYY-MM-DD`, required when `status` is `verified` |
| `confidence` | `low`, `medium` or `high` |
| `status` | `unverified` (no source yet) or `verified` |

Cycles (A depends on B and B on A) are allowed but produce a warning, because they are worth a second look.

## Output

`python3 tools/build_data.py` validates the CSVs and writes `web/data.json`, which the app loads. The file is generated and not committed.
