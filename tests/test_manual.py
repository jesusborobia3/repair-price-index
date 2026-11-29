import csv
import pathlib

from repair_index.manual import ACCESS, merge, validate_coverage, validate_manual

DATA = pathlib.Path(__file__).parent.parent / "data"


def row(**kw):
    r = {"brand": "Google", "model": "Pixel 10", "part": "screen", "price": "199",
         "currency": "EUR", "country": "ES", "price_kind": "repair",
         "source_url": "https://store.google.com/es/repair-cost-estimator",
         "captured_at": "2026-11-29"}
    r.update(kw)
    return r


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_good_row_passes():
    assert validate_manual([row()]) == []


def test_bad_rows_are_reported():
    errs = validate_manual([row(part="back_glass"), row(model="Pixel 9", price="-5"),
                            row(model="Pixel 8", source_url="http://x"),
                            row(model="Pixel 7", captured_at="29/11/2026"),
                            row(model="Pixel 6", price_kind="")])
    joined = "\n".join(errs)
    assert "line 2: part" in joined
    assert "line 3: price" in joined
    assert "line 4: source_url" in joined
    assert "line 5: captured_at" in joined
    assert "line 6: empty price_kind" in joined


def test_duplicates_are_reported():
    assert any("duplicate" in e for e in validate_manual([row(), row()]))


def test_fetched_price_wins_over_manual():
    fetched = [row(price="150")]
    out = merge(fetched, [row(price="199"), row(model="Pixel 9")])
    assert [r["price"] for r in out if r["model"] == "Pixel 10"] == ["150"]
    assert len(out) == 2


def test_shipped_files_are_valid():
    assert validate_manual(read("manual.csv")) == []
    cov = read("coverage.csv")
    assert validate_coverage(cov) == []
    assert {r["access"] for r in cov} <= ACCESS
    # every brand in the price table has a coverage row
    brands = {r["brand"] for r in read("prices.csv")}
    assert brands <= {r["brand"] for r in cov}
