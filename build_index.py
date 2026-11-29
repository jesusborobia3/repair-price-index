#!/usr/bin/env python3
"""Write data/index.csv: repair price as % of launch price.

Inputs: data/prices.csv (fetch.py) and data/launch_prices.csv (by hand, with source).
No network.
"""
from __future__ import annotations

import csv
import pathlib

from repair_index.index import INDEX_KEYS, build_index

DATA = pathlib.Path(__file__).parent / "data"


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    rows = build_index(read("prices.csv"), read("launch_prices.csv"))
    with open(DATA / "index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=INDEX_KEYS)
        w.writeheader()
        w.writerows(rows)
    bands = {}
    for r in rows:
        bands[(r["part"], r["band"])] = bands.get((r["part"], r["band"]), 0) + 1
    print(f"{len(rows)} rows -> data/index.csv")
    for (part, b), n in sorted(bands.items()):
        print(f"  {part:13} {b:10} {n}")


if __name__ == "__main__":
    main()
