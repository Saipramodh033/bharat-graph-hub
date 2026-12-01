#!/usr/bin/env python3
"""Validate the CSV data and build web/data.json for the web app.

Usage:  python3 tools/build_data.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import validate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main():
    errors, warnings, stats, sectors, companies, links = validate(ROOT / "data")
    for w in warnings:
        print("warning:", w)
    if errors:
        for e in errors:
            print("error:  ", e)
        print("Not building: fix the errors above first.")
        return 1
    out = {
        "stats": stats,
        "sectors": {s["name"]: s["color"] for s in sectors},
        "companies": [
            {"id": c["id"], "name": c["name"], "kind": c["kind"], "sector": c["sector"],
             "country": c["country"], "nse_symbol": c["nse_symbol"]}
            for c in companies
        ],
        "links": [
            {"from": l["from"], "to": l["to"], "strength": int(l["strength"]), "reason": l["reason"],
             "source_url": l["source_url"], "source_date": l["source_date"],
             "confidence": l["confidence"], "status": l["status"]}
            for l in links
        ],
    }
    target = ROOT / "web" / "data.json"
    target.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {target.relative_to(ROOT)}: {stats['companies']} companies, {stats['links']} links ({stats['verified']} verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
