import csv
import pathlib

from repair_index.index import band, build_index, missing_launch

DATA = pathlib.Path(__file__).parent.parent / "data"


def p(model, part, price, brand="Apple", cur="EUR"):
    return {"brand": brand, "model": model, "part": part, "price": str(price),
            "currency": cur, "country": "ES", "price_kind": "repair",
            "source_url": "u", "captured_at": "2026-11-29"}


L = [{"brand": "Apple", "model": "iPhone 17", "launch_price": "959", "currency": "EUR",
      "country": "ES", "storage": "256GB", "launched": "2025-09", "source_url": "s"}]


def test_band_edges():
    assert band(19.9) == "low"
    assert band(20) == "borderline"
    assert band(30) == "borderline"
    assert band(30.1) == "high"


def test_share_and_sort():
    rows = build_index([p("iPhone 17", "battery", 109), p("iPhone 17", "screen", 405)], L)
    assert [(r["part"], r["share_pct"], r["band"]) for r in rows] == [
        ("battery", 11.4, "low"), ("screen", 42.2, "high")]


def test_unmatched_and_other_currency_are_skipped():
    rows = build_index([p("iPhone 99", "screen", 1), p("iPhone 17", "screen", 400, cur="GBP")], L)
    assert rows == []
    assert missing_launch([p("iPhone 99", "screen", 1)], L) == [("Apple", "iPhone 99")]


def test_launch_csv_is_well_formed():
    with open(DATA / "launch_prices.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 30
    keys = set()
    for r in rows:
        assert float(r["launch_price"]) > 0
        assert r["source_url"].startswith("https://")
        assert r["currency"] == "EUR"
        assert (r["brand"], r["model"]) not in keys
        keys.add((r["brand"], r["model"]))


def test_every_launch_row_matches_a_repair_price():
    with open(DATA / "launch_prices.csv", newline="", encoding="utf-8") as f:
        launches = {(r["brand"], r["model"]) for r in csv.DictReader(f)}
    with open(DATA / "prices.csv", newline="", encoding="utf-8") as f:
        priced = {(r["brand"], r["model"]) for r in csv.DictReader(f)}
    assert launches - priced == set()
