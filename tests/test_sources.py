import json
import pathlib

import pytest

from repair_index import sources as S

FX = pathlib.Path(__file__).parent / "fixtures"
NOW = "2026-11-29"


@pytest.mark.parametrize("text,expected", [
    ("€1.149", 1149.0), ("€55", 55.0), ("€ 99,95", 99.95), ("115", 115.0),
    ("N/A", None), ("", None), (None, None), ("1,234.50", 1234.5), ("€149,00", 149.0),
])
def test_parse_money(text, expected):
    assert S.parse_money(text) == expected


def test_apple():
    rows = S.parse_apple(json.loads((FX / "apple.json").read_text()), NOW)
    got = {(r["model"], r["part"]): r["price"] for r in rows}
    assert got[("iPhone 18 Pro Max", "screen")] == 489
    assert got[("iPhone 18 Pro Max", "battery")] == 149
    assert got[("iPhone Duo", "screen")] == 1149  # inner screen
    assert got[("iPhone Duo", "screen_outer")] == 489
    assert got[("iPhone SE (3rd generation)", "battery")] == 79  # nbsp removed
    assert all(r["country"] == "ES" and r["price_kind"] == "repair" for r in rows)
    assert set(rows[0]) == set(S.ROW_KEYS)


def test_samsung_splits_foldables_and_skips_na():
    rows = S.parse_samsung(json.loads((FX / "samsung.json").read_text()), NOW)
    got = {(r["model"], r["part"]): r["price"] for r in rows}
    assert got[("Galaxy Z Flip8", "screen")] == 389
    assert got[("Galaxy Z Flip8", "screen_outer")] == 154
    assert got[("Galaxy S23 FE", "battery")] == 94
    assert ("Galaxy S24", "battery") not in got  # blank value
    assert ("Galaxy A04s", "battery") not in got  # "N/A\t"
    assert ("Galaxy A18 LTE", "battery") not in got
    assert not any(r["model"] == "test" for r in rows)


def test_oneplus_parts_in_euro_for_spain():
    fx = json.loads((FX / "oneplus.json").read_text())
    rows = S.parse_oneplus(fx["models"], fx["prices"], NOW)
    got = {(r["model"], r["part"]): r["price"] for r in rows}
    assert got == {("OnePlus 10 Pro", "screen"): 222.0, ("OnePlus 10 Pro", "battery"): 18.0,
                   ("OnePlus Open", "screen"): 499.0}
    assert all(r["price_kind"] == "part" for r in rows)


def test_fairphone_table():
    rows = S.parse_fairphone((FX / "fairphone.html").read_text(), NOW)
    got = {(r["model"], r["part"]): r["price"] for r in rows}
    assert got == {("Fairphone 5", "battery"): 39.95, ("Fairphone 5", "screen"): 99.95}


def test_fairphone_without_table_returns_nothing():
    assert S.parse_fairphone("<html><body>nothing</body></html>", NOW) == []
