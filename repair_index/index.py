"""Join repair prices with launch prices and compute the share.

ADEME (France) found people stop repairing once the cost goes above
20-30 % of the device price, so the band is:
  under 20 %  -> "low"
  20-30 %     -> "borderline"
  over 30 %   -> "high"
"""
from __future__ import annotations

INDEX_KEYS = [
    "brand", "model", "part", "price", "price_kind", "repair_country",
    "launch_price", "launch_country", "launch_storage", "launched",
    "share_pct", "band", "repair_source", "launch_source", "captured_at",
]


def band(share_pct: float) -> str:
    if share_pct < 20:
        return "low"
    if share_pct <= 30:
        return "borderline"
    return "high"


def build_index(prices: list[dict], launches: list[dict]) -> list[dict]:
    """One row per (model, part) that has both a repair price and a launch price.

    Launch rows are matched by exact (brand, model). Models without a launch
    price are left out rather than guessed.
    """
    by_model = {(l["brand"], l["model"]): l for l in launches}
    out = []
    for p in prices:
        l = by_model.get((p["brand"], p["model"]))
        if not l:
            continue
        launch = float(l["launch_price"])
        if launch <= 0 or p["currency"] != l["currency"]:
            continue
        share = round(float(p["price"]) / launch * 100, 1)
        out.append(dict(zip(INDEX_KEYS, [
            p["brand"], p["model"], p["part"], float(p["price"]), p["price_kind"],
            p["country"], launch, l["country"], l.get("storage", ""),
            l.get("launched", ""), share, band(share), p["source_url"],
            l["source_url"], p["captured_at"],
        ])))
    out.sort(key=lambda r: (r["part"], -r["share_pct"]))
    return out


def missing_launch(prices: list[dict], launches: list[dict], since_models: set | None = None) -> list[tuple]:
    """(brand, model) pairs with a repair price but no launch price."""
    have = {(l["brand"], l["model"]) for l in launches}
    return sorted({(p["brand"], p["model"]) for p in prices} - have)
