"""Compare two price snapshots and keep a source when its download fails.

No network here, so it is testable. A "snapshot" is a list of rows with
ROW_KEYS (see sources.py). Rows are matched on (brand, model, part, country,
price_kind), so a price that moves from one country to another shows up as a
removal plus an addition instead of a fake change.
"""
from __future__ import annotations

CHANGE_KEYS = ["date", "brand", "model", "part", "country", "price_kind",
               "change", "old_price", "new_price", "delta_pct", "source_url"]


def key(r: dict) -> tuple:
    return (r["brand"], r["model"], r["part"], r["country"], r["price_kind"])


def _pct(old: float, new: float) -> str:
    return f"{(new - old) / old * 100:+.1f}" if old else ""


def diff(old: list[dict], new: list[dict], date: str) -> list[dict]:
    """Rows for prices that were added, removed or changed between snapshots."""
    before = {key(r): r for r in old}
    after = {key(r): r for r in new}
    out = []
    for k in sorted(before.keys() | after.keys()):
        o, n = before.get(k), after.get(k)
        if o and n:
            op, np_ = float(o["price"]), float(n["price"])
            if abs(op - np_) < 0.005:
                continue
            change, oldv, newv, pct, url = "changed", op, np_, _pct(op, np_), n["source_url"]
        elif n:
            change, oldv, newv, pct, url = "added", "", float(n["price"]), "", n["source_url"]
        else:
            change, oldv, newv, pct, url = "removed", float(o["price"]), "", "", o["source_url"]
        out.append(dict(zip(CHANGE_KEYS, [date, *k, change, oldv, newv, pct, url])))
    return out


def carry_over(old: list[dict], new: list[dict], failed: list[str]) -> list[dict]:
    """Add back the previous rows of every source that failed this run.

    `failed` holds fetcher names ("apple", "samsung"...), matched to the brand
    in lower case. The kept rows keep their old captured_at, so the site still
    shows how old each number is.
    """
    dead = {f.lower() for f in failed}
    have = {key(r) for r in new}
    kept = [r for r in old if r["brand"].lower() in dead and key(r) not in have]
    return new + kept


def summarise(changes: list[dict]) -> dict:
    s = {"added": 0, "removed": 0, "up": 0, "down": 0}
    for c in changes:
        if c["change"] == "changed":
            s["up" if float(c["new_price"]) > float(c["old_price"]) else "down"] += 1
        else:
            s[c["change"]] += 1
    return s
