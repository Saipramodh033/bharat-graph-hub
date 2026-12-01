# Contributing

Thank you for helping. This project is only as good as its sources, so the rules below are mostly about sources.

## The most useful contributions

1. **Verify an existing link.** Find a public source that supports a link in `data/links.csv`, then set `status` to `verified` and fill `source_url`, `source_date` and `confidence`. If the source contradicts the link, fix or remove it.
2. **Add a new link** between companies already in `data/companies.csv`.
3. **Add a company** to `data/companies.csv` (and its links).
4. **Add deeper tiers**, such as the suppliers of a supplier.

## Allowed sources

Use **public** sources only:

- annual reports, investor presentations and earnings-call transcripts published by the company
- stock exchange filings (NSE, BSE), BRSR reports, SEBI filings
- regulator and government publications
- reputable news reports (use `confidence = medium` unless the numbers are explicit)

Do **not** copy data from paid databases (Bloomberg, FactSet, Capital IQ, Panjiva and similar), do not use non-public or insider information, and do not scrape sites whose terms forbid it. If you are unsure whether you may use a source, leave it out and ask in the pull request.

## How to add or change a link

1. Fork the repo and edit `data/links.csv` (a spreadsheet editor is fine, but save as plain UTF-8 CSV).
2. Fill every column:

| Column | What to put |
|---|---|
| `from` | company id of the one being depended on (the supplier, client, parent) |
| `to` | company id of the one that depends on it |
| `strength` | 1, 2 or 3 (guide below) |
| `reason` | short plain description, ideally with the number from the source, e.g. `Steel, about 20% of purchases` |
| `source_url` | link to the exact document (a PDF with a page number in the reason is ideal) |
| `source_date` | date of the document: `YYYY`, `YYYY-MM` or `YYYY-MM-DD` |
| `confidence` | `high`, `medium` or `low` (guide below) |
| `status` | `verified` only if `source_url` and `source_date` are filled; otherwise `unverified` |

3. Run `python3 tools/validate.py`. It must print `OK`.
4. Open a pull request. Describe what the source says in a sentence.

New company ids are short, uppercase and unique (`TATASTEEL`, not `Tata Steel Ltd`). Add `nse_symbol` when you know it for certain. Use `kind = group` for an aggregate such as "Chinese solar cell makers", and `kind = company` for a single company.

## Strength guide

Strength describes how much **B** depends on **A**. These are guides, not exact rules. Put the number in `reason` when you have one.

- **3 (strong):** roughly more than 25% of B's revenue or costs, or A is the sole or near-sole source and B could not switch quickly, or A is a parent or licensor B cannot operate without.
- **2 (medium):** roughly 10 to 25%, or important but B could switch within about a year.
- **1 (weak):** roughly under 10%, or easily replaced.

## Confidence guide

- **high:** the source states the relationship explicitly, with numbers.
- **medium:** the source states it qualitatively (for example "our key supplier"), or it is reported credibly in the news.
- **low:** inferred, or unverified seed data.

## Code changes

The code uses only the Python standard library and plain JavaScript, with no build step. Keep it that way unless there is a strong reason. Add a test in `tests/` for validator changes.

## Conduct

Be respectful and assume good intent. Do not use this project to make claims about individuals, and do not present the data as investment advice.
