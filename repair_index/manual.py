"""Hand-captured prices (data/manual.csv) and the brand coverage table.

Some makers have no price list a script can read: Google only shows prices
inside an interactive estimator, Xiaomi answers its price API with a reCAPTCHA
challenge, and Motorola publishes no price at all. Prices for those brands can
be added by hand to data/manual.csv, one row per price, with the same columns
as data/prices.csv. Every row is checked here before it goes into the index.
"""
from __future__ import annotations

import datetime as dt

from .sources import ROW_KEYS

PARTS = {"screen", "screen_outer", "battery"}
KINDS = {"repair", "part"}
ACCESS = {"api", "html", "interactive", "captcha", "none"}
COVERAGE_KEYS = ["brand", "country", "access", "price_kind", "url", "note", "checked_at"]


def _is_date(s: str) -> bool:
    try:
        dt.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def validate_manual(rows: list[dict]) -> list[str]:
    """Return a list of problems, one string per bad field. Empty means OK."""
    errors = []
    seen = set()
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        where = f"manual.csv line {i}"
        missing = [k for k in ROW_KEYS if not (r.get(k) or "").strip()]
        if missing:
            errors.append(f"{where}: empty {', '.join(missing)}")
            continue
        if r["part"] not in PARTS:
            errors.append(f"{where}: part must be one of {sorted(PARTS)}")
        if r["price_kind"] not in KINDS:
            errors.append(f"{where}: price_kind must be one of {sorted(KINDS)}")
        try:
            if float(r["price"]) <= 0:
                raise ValueError
        except ValueError:
            errors.append(f"{where}: price must be a positive number")
        if not r["source_url"].startswith("https://"):
            errors.append(f"{where}: source_url must be an https:// link to the maker's page")
        if not _is_date(r["captured_at"]):
            errors.append(f"{where}: captured_at must be YYYY-MM-DD")
        if len(r["currency"]) != 3 or len(r["country"]) != 2:
            errors.append(f"{where}: currency is ISO 4217 (EUR) and country ISO 3166 (ES)")
        key = (r["brand"], r["model"], r["part"], r["country"])
        if key in seen:
            errors.append(f"{where}: duplicate {key}")
        seen.add(key)
    return errors


def merge(fetched: list[dict], manual: list[dict]) -> list[dict]:
    """Fetched prices plus manual ones. A fetched price wins over a manual one
    for the same brand, model, part and country, since it is fresher."""
    have = {(r["brand"], r["model"], r["part"], r["country"]) for r in fetched}
    extra = [r for r in manual if (r["brand"], r["model"], r["part"], r["country"]) not in have]
    return fetched + extra


def validate_coverage(rows: list[dict]) -> list[str]:
    errors = []
    for i, r in enumerate(rows, start=2):
        where = f"coverage.csv line {i}"
        if r.get("access") not in ACCESS:
            errors.append(f"{where}: access must be one of {sorted(ACCESS)}")
        if not (r.get("url") or "").startswith("https://"):
            errors.append(f"{where}: url must be https://")
        if not _is_date(r.get("checked_at") or ""):
            errors.append(f"{where}: checked_at must be YYYY-MM-DD")
    return errors
