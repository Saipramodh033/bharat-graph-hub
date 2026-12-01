# Bharat Graph Hub

An open dataset and explorer for **who depends on whom among Indian listed companies**, including the foreign suppliers, clients and parents they rely on.

Arrow `A → B` means **B depends on A** (A supplies B, buys from B's side as a key client, licenses to B, owns B, and so on). Each link has a strength from 1 to 3, a reason, and, once verified, a public source.

> **Status: early alpha.** The 90 companies and 102 links in the repo are *seed data* written from general knowledge. **None of them has a source yet** (`status = unverified`). Turning them into sourced, verified links is the main work of this project. See [CONTRIBUTING.md](CONTRIBUTING.md).

## What you can do with it

- **Flow view:** layered left-to-right map of dependency chains. Hover to trace a whole chain, click to focus.
- **Focus filters:** for a selected company, filter by **strength** (weak / medium / strong), **distance** (1, 2, 3 or all levels) and **direction** (depends on / depended on by), or switch on the **disruption view** to see who is exposed if it is hit.
- **Sectors view:** how much each Indian sector depends on foreign sources.
- **Matrix view:** a grid of every dependency, grouped by sector, foreign inputs on top.
- **Verified-only toggle:** show only links that have a public source.

## Run it locally

You need Python 3.9 or newer. There are no other dependencies.

```bash
python3 tools/validate.py            # check the data
python3 tools/build_data.py          # CSV -> web/data.json
python3 -m http.server -d web 8000   # open http://localhost:8000
```

Run the tests with `python3 -m unittest discover -s tests`.

## Repository layout

```
data/        the dataset (CSV, one file per table) and its schema
tools/       validate.py (data checks) and build_data.py (CSV -> JSON for the app)
web/         static web app (no build step, no framework)
tests/       unit tests for the validator
.github/     CI: validation on every pull request, site deployment to GitHub Pages
```

The data is the foundation: everything else (the app, future APIs, notebooks) is built from the files in `data/`. See [data/SCHEMA.md](data/SCHEMA.md).

## Roadmap

1. **v0.1 (now):** schema, validator, CI, explorer, unverified seed data.
2. **v0.2:** verify the seed links sector by sector against annual reports and exchange filings, and add second- and third-tier suppliers so that the 3-level view is meaningful. Today the longest chain is only 2 hops.
3. **v0.3:** an extraction helper that proposes links from annual reports for a human to review, never merged automatically.
4. **Later:** NSE symbols for every company, a query API on the same files, exports for notebooks.

## Contributing

The most useful contribution is a **verified link**: a supplier or customer relationship with a public source. You can do it with a spreadsheet editor and a pull request. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Licenses

- Code: [MIT](LICENSE)
- Data (`data/`): [CC BY 4.0](LICENSE-DATA.md). Credit "bharat-graph-hub contributors".

## Disclaimer

This is a research and learning tool. It is not investment advice, the data may be incomplete or wrong, and strengths are judgement calls. Do your own research.
