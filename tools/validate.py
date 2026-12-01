#!/usr/bin/env python3
"""Validate the bharat-graph-hub dataset (standard library only).

Usage:  python3 tools/validate.py [data_dir]
Exit code 1 if any error is found. Warnings never fail the check.
"""
import csv
import re
import sys
from pathlib import Path

ID_RE = re.compile(r"^[A-Z0-9_]+$")
DATE_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
URL_RE = re.compile(r"^https?://\S+$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
KINDS = {"company", "group"}
STATUSES = {"unverified", "verified"}
CONFIDENCE = {"low", "medium", "high"}

COMPANY_COLS = ["id", "name", "kind", "sector", "country", "nse_symbol"]
LINK_COLS = ["from", "to", "strength", "reason", "source_url", "source_date", "confidence", "status"]
SECTOR_COLS = ["name", "color"]


def read_csv(path, required_cols, errors):
    if not path.exists():
        errors.append(f"{path.name}: file not found")
        return []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in required_cols if c not in (reader.fieldnames or [])]
        if missing:
            errors.append(f"{path.name}: missing columns {missing}")
            return []
        return [{k: (v or "").strip() for k, v in row.items()} for row in reader]


def validate(data_dir):
    """Return (errors, warnings, stats, sectors, companies, links)."""
    data_dir = Path(data_dir)
    errors, warnings = [], []
    sectors = read_csv(data_dir / "sectors.csv", SECTOR_COLS, errors)
    companies = read_csv(data_dir / "companies.csv", COMPANY_COLS, errors)
    links = read_csv(data_dir / "links.csv", LINK_COLS, errors)

    sector_names = set()
    for i, s in enumerate(sectors, start=2):
        if not s["name"]:
            errors.append(f"sectors.csv line {i}: empty name")
        elif s["name"] in sector_names:
            errors.append(f"sectors.csv line {i}: duplicate sector '{s['name']}'")
        sector_names.add(s["name"])
        if not COLOR_RE.match(s["color"]):
            errors.append(f"sectors.csv line {i}: color must look like #aabbcc, got '{s['color']}'")

    ids = {}
    for i, c in enumerate(companies, start=2):
        where = f"companies.csv line {i} ({c['id'] or '?'})"
        if not ID_RE.match(c["id"]):
            errors.append(f"{where}: id must be uppercase letters, digits or underscore")
        if c["id"] in ids:
            errors.append(f"{where}: duplicate id")
        ids[c["id"]] = c
        if not c["name"]:
            errors.append(f"{where}: name is required")
        if c["kind"] not in KINDS:
            errors.append(f"{where}: kind must be one of {sorted(KINDS)}")
        if c["sector"] not in sector_names:
            errors.append(f"{where}: unknown sector '{c['sector']}' (add it to sectors.csv)")
        if not c["country"]:
            errors.append(f"{where}: country is required")

    seen = set()
    touched = set()
    for i, l in enumerate(links, start=2):
        where = f"links.csv line {i} ({l['from']}->{l['to']})"
        for end in ("from", "to"):
            if l[end] not in ids:
                errors.append(f"{where}: unknown company id '{l[end]}'")
        if l["from"] == l["to"]:
            errors.append(f"{where}: a company cannot depend on itself")
        pair = (l["from"], l["to"])
        if pair in seen:
            errors.append(f"{where}: duplicate link")
        seen.add(pair)
        touched.update(pair)
        if l["strength"] not in {"1", "2", "3"}:
            errors.append(f"{where}: strength must be 1, 2 or 3")
        if not l["reason"]:
            errors.append(f"{where}: reason is required")
        if l["confidence"] not in CONFIDENCE:
            errors.append(f"{where}: confidence must be one of {sorted(CONFIDENCE)}")
        if l["status"] not in STATUSES:
            errors.append(f"{where}: status must be one of {sorted(STATUSES)}")
        if l["source_url"] and not URL_RE.match(l["source_url"]):
            errors.append(f"{where}: source_url must start with http:// or https://")
        if l["source_date"] and not DATE_RE.match(l["source_date"]):
            errors.append(f"{where}: source_date must be YYYY, YYYY-MM or YYYY-MM-DD")
        if l["status"] == "verified":
            if not l["source_url"]:
                errors.append(f"{where}: verified links need a source_url")
            if not l["source_date"]:
                errors.append(f"{where}: verified links need a source_date")

    for cid in ids:
        if cid not in touched:
            warnings.append(f"company {cid} has no links")

    # Cycles are allowed (mutual dependence exists) but are worth a look.
    adj = {}
    for l in links:
        adj.setdefault(l["from"], []).append(l["to"])
    state = {}

    def dfs(n, stack):
        state[n] = 1
        for m in adj.get(n, []):
            if state.get(m) == 1:
                warnings.append("cycle: " + " -> ".join(stack[stack.index(m):] + [m]) if m in stack else f"cycle through {m}")
            elif m not in state:
                dfs(m, stack + [m])
        state[n] = 2

    for n in list(adj):
        if n not in state:
            dfs(n, [n])

    verified = sum(1 for l in links if l["status"] == "verified")
    stats = {"sectors": len(sectors), "companies": len(companies), "links": len(links), "verified": verified}
    return errors, warnings, stats, sectors, companies, links


def main(argv):
    data_dir = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent / "data"
    errors, warnings, stats, *_ = validate(data_dir)
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:  ", e)
    pct = round(100 * stats["verified"] / stats["links"]) if stats["links"] else 0
    print(f"{stats['companies']} companies, {stats['links']} links, {stats['verified']} verified ({pct}%), {stats['sectors']} sectors")
    if errors:
        print(f"FAILED with {len(errors)} error(s)")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
