"""Render the static site from the CSV files. Standard library only."""
from __future__ import annotations

from html import escape

BAND_LABEL = {
    "low": "under 20 %",
    "borderline": "20-30 %",
    "high": "over 30 %",
}
ACCESS_LABEL = {
    "api": "script can read it",
    "html": "in the page",
    "interactive": "only by clicking",
    "captcha": "behind a reCAPTCHA",
    "none": "not published",
}
PART_LABEL = {"screen": "Screen", "screen_outer": "Outer screen", "battery": "Battery"}


def e(v) -> str:
    return escape(str(v), quote=True)


def money(v) -> str:
    f = float(v)
    return f"{f:,.0f} €" if f == int(f) else f"{f:,.2f} €"


def _link(url: str, text: str) -> str:
    if not url.startswith("https://"):
        return e(text)
    return f'<a href="{e(url)}" rel="nofollow noopener">{e(text)}</a>'


def index_rows(rows: list[dict]) -> str:
    out = []
    for r in sorted(rows, key=lambda r: -float(r["share_pct"])):
        band = r["band"] if r["band"] in BAND_LABEL else "borderline"
        out.append(
            "<tr>"
            f"<td>{e(r['brand'])}</td>"
            f"<td>{e(r['model'])}</td>"
            f"<td>{e(PART_LABEL.get(r['part'], r['part']))}</td>"
            f"<td class=n data-v=\"{e(r['price'])}\">{_link(r['repair_source'], money(r['price']))}"
            f" <small>{e(r['price_kind'])}, {e(r['repair_country'])}</small></td>"
            f"<td class=n data-v=\"{e(r['launch_price'])}\">{_link(r['launch_source'], money(r['launch_price']))}"
            f" <small>{e(r['launch_storage'])}, {e(r['launched'])}</small></td>"
            f"<td class=\"n {band}\" data-v=\"{e(r['share_pct'])}\">{e(r['share_pct'])} %</td>"
            "</tr>"
        )
    return "\n".join(out)


def coverage_rows(rows: list[dict]) -> str:
    out = []
    for r in rows:
        acc = r["access"]
        out.append(
            "<tr>"
            f"<td>{_link(r['url'], r['brand'])}</td>"
            f"<td>{e(r['country'])}</td>"
            f"<td class=\"acc {e(acc)}\">{e(ACCESS_LABEL.get(acc, acc))}</td>"
            f"<td>{e(r['note'])}</td>"
            "</tr>"
        )
    return "\n".join(out)


def summary(rows: list[dict]) -> dict:
    screens = [r for r in rows if r["part"] == "screen"]
    batteries = [r for r in rows if r["part"] == "battery"]
    worst = max(screens, key=lambda r: float(r["share_pct"])) if screens else None
    return {
        "pairs": len(rows),
        "screens": len(screens),
        "screens_high": sum(1 for r in screens if r["band"] == "high"),
        "battery_min": min((float(r["share_pct"]) for r in batteries), default=0),
        "battery_max": max((float(r["share_pct"]) for r in batteries), default=0),
        "worst": worst,
    }


def render(template: str, index: list[dict], coverage: list[dict], n_prices: int, date: str) -> str:
    s = summary(index)
    worst = s["worst"]
    worst_txt = (
        f"{e(worst['brand'])} {e(worst['model'])} ({e(worst['share_pct'])} %)" if worst else "-"
    )
    repl = {
        "{{DATE}}": e(date),
        "{{N_PRICES}}": str(n_prices),
        "{{N_PAIRS}}": str(s["pairs"]),
        "{{N_SCREENS}}": str(s["screens"]),
        "{{N_SCREENS_HIGH}}": str(s["screens_high"]),
        "{{BATT_MIN}}": f"{s['battery_min']:.0f}",
        "{{BATT_MAX}}": f"{s['battery_max']:.0f}",
        "{{WORST}}": worst_txt,
        "{{INDEX_ROWS}}": index_rows(index),
        "{{COVERAGE_ROWS}}": coverage_rows(coverage),
    }
    for k, v in repl.items():
        template = template.replace(k, v)
    return template
