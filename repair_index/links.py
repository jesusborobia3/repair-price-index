"""Bookkeeping for the source-link checker. No network here."""
from __future__ import annotations

LINK_KEYS = ["url", "used_in", "status", "fails", "broken", "checked_at"]


def collect_urls(tables: dict[str, list[dict]]) -> dict[str, str]:
    """Map each unique https:// source URL to the files that cite it."""
    seen: dict[str, set[str]] = {}
    for name, rows in tables.items():
        for r in rows:
            for col in ("source_url", "url"):
                u = (r.get(col) or "").strip()
                if u.startswith("https://"):
                    seen.setdefault(u, set()).add(name)
    return {u: " ".join(sorted(v)) for u, v in seen.items()}


def ok(status: int) -> bool:
    return 200 <= status < 400


def merge_status(previous: list[dict], checked: dict[str, int],
                 used_in: dict[str, str], date: str) -> list[dict]:
    """New links.csv rows. `fails` counts failed runs in a row; broken at 2."""
    prev = {r["url"]: r for r in previous}
    out = []
    for url in sorted(checked):
        st = checked[url]
        fails = 0 if ok(st) else int(prev.get(url, {}).get("fails") or 0) + 1
        out.append(dict(zip(LINK_KEYS, [url, used_in.get(url, ""), st, fails,
                                        "yes" if fails >= 2 else "no", date])))
    return out
