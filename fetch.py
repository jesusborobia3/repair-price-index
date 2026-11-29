#!/usr/bin/env python3
"""Download official repair prices and write data/prices.csv and data/prices.json.

Usage: python3 fetch.py [--only apple,samsung,oneplus,fairphone]
One polite request per source (OnePlus: one per model, 1 s apart).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.request

from repair_index import sources as S
from repair_index.changes import CHANGE_KEYS, carry_over, diff, summarise

UA = "repair-price-index/0.1 (+https://github.com/jesusborobia3/repair-price-index)"
BROWSER_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
ONEPLUS_CLIENT = "69398d923ac142d7a369cb3b519f65e1"  # public id embedded in oneplus.com
DATA = pathlib.Path(__file__).parent / "data"


def get(url, headers=None, body=None):
    req = urllib.request.Request(url, data=body, headers={"User-Agent": BROWSER_UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def oneplus_call(method, biz):
    body = json.dumps({"method": method, "client_id": ONEPLUS_CLIENT, "biz_content": biz}).encode()
    return json.loads(get(S.ONEPLUS_API, {"Content-Type": "application/json"}, body))


def fetch_apple(now):
    data = json.loads(get(S.APPLE_API, {"Referer": S.APPLE_PAGE}))
    return S.parse_apple(data, now)


def fetch_samsung(now):
    return S.parse_samsung(json.loads(get(S.SAMSUNG_API)), now)


def fetch_oneplus(now):
    models = oneplus_call("cs.selfService.machineClassify.query", {"storeCode": "es"})
    prices = {}
    for m in models.get("data", []):
        if S.ONEPLUS_SKIP.search(m.get("pathValue", "")):
            continue
        key = str(m["pathKey"])
        prices[key] = oneplus_call("cs.selfService.sparepartsRepairPrice.query",
                                   {"machineTypes": key, "country": "es"})
        time.sleep(1)
    return S.parse_oneplus(models, prices, now)


def fetch_fairphone(now):
    return S.parse_fairphone(get(S.FAIRPHONE_PAGE), now)


FETCHERS = {"apple": fetch_apple, "samsung": fetch_samsung,
            "oneplus": fetch_oneplus, "fairphone": fetch_fairphone}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=",".join(FETCHERS))
    args = ap.parse_args(argv)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    rows, failed = [], []
    for name in args.only.split(","):
        try:
            got = FETCHERS[name](now)
            print(f"{name}: {len(got)} rows")
            rows += got
        except Exception as e:  # keep the other sources
            print(f"{name}: FAILED {e!r}", file=sys.stderr)
            failed.append(name)
    old = read_csv(DATA / "prices.csv")
    skipped = [n for n in FETCHERS if n not in args.only.split(",")]
    rows = carry_over(old, rows, failed + skipped)  # --only must not drop other brands
    rows.sort(key=lambda r: (r["brand"], r["model"], r["part"]))
    DATA.mkdir(exist_ok=True)
    changes = diff(old, rows, now) if old else []
    write_outputs(rows, changes, failed, now)
    s = summarise(changes)
    print(f"changes: {s['up']} up, {s['down']} down, {s['added']} added, {s['removed']} removed")
    return 1 if failed and not rows else 0


def read_csv(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_outputs(rows, changes, failed, now):
    with open(DATA / "prices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=S.ROW_KEYS)
        w.writeheader()
        w.writerows(rows)
    (DATA / "prices.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    log = DATA / "changes.csv"
    new_log = not log.exists()
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CHANGE_KEYS)
        if new_log:
            w.writeheader()
        w.writerows(changes)
    status = {"run_at": now, "failed_sources": failed, "rows": len(rows),
              "changes": summarise(changes)}
    (DATA / "status.json").write_text(json.dumps(status, indent=1) + "\n", encoding="utf-8")

if __name__ == "__main__":
    sys.exit(main())
