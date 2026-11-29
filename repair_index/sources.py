"""Parsers for official repair-price sources.

Each parser takes the raw payload (already downloaded) and returns a list of
rows with the same keys (see ROW_KEYS). No network here, so it is testable.

part:       "screen", "screen_outer" (foldables / secondary screen) or "battery"
price_kind: "repair"  = official out-of-warranty repair, labour included
            "part"    = spare part only (DIY or labour billed apart)
"""
from __future__ import annotations

import html
import re

ROW_KEYS = [
    "brand", "model", "part", "price", "currency", "country",
    "price_kind", "source_url", "captured_at",
]

APPLE_PAGE = "https://support.apple.com/es-es/iphone/repair"
APPLE_API = ("https://support.apple.com/ols/api/pricing/products/services/"
             "pricing-estimate?locale=es-es&pricing_type=OOW&parent_tag_id=TAG_1754518739895")
SAMSUNG_PAGE = ("https://www.samsung.com/ie/support/mobile-devices/"
                "how-much-will-it-cost-to-repair-my-phone-screen/")
SAMSUNG_API = "https://samsung-repair-prices.s3.eu-west-2.amazonaws.com/mobile/repair-prices-by-model.json"
ONEPLUS_PAGE = "https://www.oneplus.com/es/support/repair-pricing/details"
ONEPLUS_API = "https://supportapi-eu.oneplus.com/v2/api/router"
FAIRPHONE_PAGE = "https://shop.fairphone.com/spare-parts"


def parse_money(text: str) -> float | None:
    """'€1.149' -> 1149.0, '€ 99,95' -> 99.95, '115' -> 115.0, 'N/A' -> None."""
    if text is None:
        return None
    s = re.sub(r"[^\d.,]", "", str(text))
    if not s:
        return None
    # Decimal part: last separator followed by exactly two digits.
    m = re.match(r"^(.*?)[.,](\d{2})$", s)
    if m:
        whole, dec = m.group(1), m.group(2)
    else:
        whole, dec = s, "0"
    whole = re.sub(r"[.,]", "", whole) or "0"
    return float(f"{int(whole)}.{dec}")


def _row(brand, model, part, price, currency, country, kind, url, captured_at):
    return dict(zip(ROW_KEYS, [brand, model.strip(), part, price, currency,
                               country, kind, url, captured_at]))


# ---------------------------------------------------------------- Apple
APPLE_PARTS = {
    "daños en la pantalla": "screen",
    "daños en la pantalla interior": "screen",
    "daños en la pantalla exterior": "screen_outer",
    "reparación de la batería": "battery",
}


def parse_apple(data: dict, captured_at: str) -> list[dict]:
    rows = []
    for family in data.get("products", []):
        for prod in family.get("childrenProducts", []) or []:
            model = prod.get("product_eng_title", "").replace("\xa0", " ")
            for svc in prod.get("services", []) or []:
                part = APPLE_PARTS.get(svc.get("serviceLabel", "").strip().lower())
                price = parse_money(svc.get("price"))
                if part and price is not None:
                    rows.append(_row("Apple", model, part, price, "EUR", "ES",
                                     "repair", APPLE_PAGE, captured_at))
    return rows


# -------------------------------------------------------------- Samsung
def parse_samsung(data: dict, captured_at: str) -> list[dict]:
    """Irish prices (EUR). Names like 'Galaxy Z Flip8 Inside Screen' are split."""
    rows = []
    for d in data.get("devices", []):
        name = (d.get("devicename") or "").strip()
        if not name or name.lower() == "test":
            continue
        part_screen = "screen"
        m = re.match(r"^(.*?)\s+(Inside|Outside|Main|Cover)\s+Screen$", name, re.I)
        if m:
            name = m.group(1)
            part_screen = "screen_outer" if m.group(2).lower() in ("outside", "cover") else "screen"
        for part, key in ((part_screen, "screenie"), ("battery", "batteryie")):
            price = parse_money(d.get(key))
            if price:
                rows.append(_row("Samsung", name, part, price, "EUR", "IE",
                                 "repair", SAMSUNG_PAGE, captured_at))
    return rows


# -------------------------------------------------------------- OnePlus
ONEPLUS_PARTS = {"screen": "screen", "battery": "battery"}
ONEPLUS_SKIP = re.compile(r"buds|watch|pad|band", re.I)


def parse_oneplus(models: dict, prices_by_key: dict, captured_at: str) -> list[dict]:
    """models: machineClassify response; prices_by_key: {pathKey: sparepartsRepairPrice response}."""
    rows = []
    for m in models.get("data", []):
        name = m.get("pathValue", "")
        if ONEPLUS_SKIP.search(name):
            continue
        name = name.replace("OnepPlus", "OnePlus").replace("Oneplus", "OnePlus").replace("OP Open", "OnePlus Open")
        resp = prices_by_key.get(str(m.get("pathKey"))) or {}
        for p in resp.get("data", []) or []:
            part = ONEPLUS_PARTS.get((p.get("enName") or "").strip().lower())
            countries = (p.get("country") or "").split(",")
            if part and p.get("currency") == "EUR" and "ES" in countries:
                rows.append(_row("OnePlus", name, part, p["costs"] / 100, "EUR", "ES",
                                 "part", ONEPLUS_PAGE, captured_at))
    return rows


# ------------------------------------------------------------ Fairphone
def _text_cells(raw_html: str) -> list[str]:
    s = re.sub(r"<[^>]+>", "|", raw_html)
    s = html.unescape(re.sub(r"\s+", " ", s))
    return [c.strip() for c in s.split("|") if c.strip()]


def parse_fairphone(raw_html: str, captured_at: str) -> list[dict]:
    """Reads the 'Compare repair costs' table: header row of parts, then
    'Fairphone N* repair costs' followed by one price per part."""
    cells = _text_cells(raw_html)
    rows = []
    try:
        h = cells.index("spare part:")
    except ValueError:
        return rows
    header = []
    for c in cells[h + 1:]:
        if c.lower().startswith("fairphone"):
            break
        header.append(c.lower())
    for i, c in enumerate(cells):
        m = re.match(r"^(Fairphone \d+)\*? repair costs$", c)
        if not m:
            continue
        values = cells[i + 1:i + 1 + len(header)]
        for label, val in zip(header, values):
            part = {"display": "screen", "battery": "battery"}.get(label)
            price = parse_money(val)
            if part and price:
                rows.append(_row("Fairphone", m.group(1), part, price, "EUR", "EU",
                                 "part", FAIRPHONE_PAGE, captured_at))
    return rows
