#!/usr/bin/env python3
"""Write data/index.csv: repair price as % of launch price.

Inputs: data/prices.csv (fetch.py), data/manual.csv (prices captured by hand)
and data/launch_prices.csv (by hand, with source). data/coverage.csv is checked too.
No network.
"""
from __future__ import annotations

import csv
import pathlib

import sys

from repair_index.index import INDEX_KEYS, build_index
from repair_index.manual import merge, validate_coverage, validate_manual

DATA = pathlib.Path(__file__).parent / "data"


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    manual = read("manual.csv")
    errors = validate_manual(manual) + validate_coverage(read("coverage.csv"))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)
    rows = build_index(merge(read("prices.csv"), manual), read("launch_prices.csv"))
    with open(DATA / "index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=INDEX_KEYS)
        w.writeheader()
        w.writerows(rows)
    bands = {}
    for r in rows:
        bands[(r["part"], r["band"])] = bands.get((r["part"], r["band"]), 0) + 1
    print(f"{len(rows)} rows -> data/index.csv ({len(manual)} manual prices)")
    for (part, b), n in sorted(bands.items()):
        print(f"  {part:13} {b:10} {n}")


if __name__ == "__main__":
    main()
