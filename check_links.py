#!/usr/bin/env python3
"""Check every source link in data/*.csv and write data/links.csv.

One request per unique https:// URL, 1 s apart. HEAD first, GET if the site
refuses HEAD. A link counts as broken only after two failed runs in a row
(see repair_index.links), so a site that is down for an hour doesn't get
flagged. Exit code is 0 even with broken links: the site shows them.
"""
from __future__ import annotations

import csv
import datetime as dt
import pathlib
import sys
import time
import urllib.error
import urllib.request

from repair_index.links import LINK_KEYS, collect_urls, merge_status

DATA = pathlib.Path(__file__).parent / "data"
SOURCES = ["prices.csv", "manual.csv", "launch_prices.csv", "coverage.csv"]
UA = "repair-price-index-linkcheck/1.0 (+https://github.com/jesusborobia3/repair-price-index)"


def read(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# Some sites refuse HEAD with one of these but answer GET normally
# (es-es.support.motorola.com sends 401 to HEAD, 200 to GET).
HEAD_RETRY = (401, 403, 405, 501)


def status_of(url: str) -> int:
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in HEAD_RETRY:
                continue
            return e.code
        except Exception:
            if method == "HEAD":
                continue
            return 0
    return 0


def main():
    urls = collect_urls({name: read(DATA / name) for name in SOURCES})
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    checked = {}
    for url in sorted(urls):
        checked[url] = status_of(url)
        time.sleep(1)
    rows = merge_status(read(DATA / "links.csv"), checked, urls, now)
    with open(DATA / "links.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LINK_KEYS)
        w.writeheader()
        w.writerows(rows)
    broken = [r for r in rows if r["broken"] == "yes"]
    print(f"{len(rows)} links, {len(broken)} broken")
    for r in broken:
        print(f"  {r['status']} {r['url']} ({r['used_in']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
