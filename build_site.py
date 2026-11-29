#!/usr/bin/env python3
"""Write site/index.html and copy the CSV files to site/data/. No network.

Run build_index.py first so data/index.csv is current.
"""
from __future__ import annotations

import csv
import pathlib
import shutil

from repair_index.site import render

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "data"
SITE = ROOT / "site"
CSVS = ["index.csv", "prices.csv", "launch_prices.csv", "coverage.csv"]


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    index = read("index.csv")
    prices = read("prices.csv")
    coverage = read("coverage.csv")
    date = max((r["captured_at"] for r in prices), default="")
    html = render((ROOT / "template.html").read_text(encoding="utf-8"),
                  index, coverage, len(prices), date)
    (SITE / "data").mkdir(parents=True, exist_ok=True)
    (SITE / "index.html").write_text(html, encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    for name in CSVS:
        shutil.copyfile(DATA / name, SITE / "data" / name)
    print(f"site/index.html: {len(index)} rows, {len(coverage)} brands, {len(prices)} prices")


if __name__ == "__main__":
    main()
