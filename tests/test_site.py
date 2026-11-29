from repair_index.site import coverage_rows, index_rows, money, render, summary

ROW = {
    "brand": "Samsung", "model": "Galaxy A25 5G", "part": "screen", "price": "152.0",
    "price_kind": "repair", "repair_country": "IE", "launch_price": "299.0",
    "launch_country": "ES", "launch_storage": "128GB", "launched": "2023-12",
    "share_pct": "50.8", "band": "high", "repair_source": "https://www.samsung.com/ie/x",
    "launch_source": "https://news.samsung.com/es/y", "captured_at": "2026-11-29",
}
BATT = dict(ROW, part="battery", price="30", share_pct="10.0", band="low")


def test_money():
    assert money("109.0") == "109 €"
    assert money("338.99") == "338.99 €"


def test_index_rows_sorted_by_share_and_coloured():
    html = index_rows([BATT, ROW])
    assert html.index("50.8 %") < html.index("10.0 %")
    assert 'class="n high"' in html and 'class="n low"' in html
    assert 'href="https://www.samsung.com/ie/x"' in html


def test_escapes_and_drops_non_https_links():
    evil = dict(ROW, model="<script>x</script>", repair_source="javascript:alert(1)")
    html = index_rows([evil])
    assert "<script>" not in html
    assert "javascript:" not in html


def test_unknown_band_falls_back():
    assert 'class="n borderline"' in index_rows([dict(ROW, band="??")])


def test_coverage_labels():
    html = coverage_rows([{"brand": "Xiaomi", "country": "ES", "access": "captcha",
                           "url": "https://www.mi.com/es/", "note": "reCAPTCHA"}])
    assert "behind a reCAPTCHA" in html and 'class="acc captcha"' in html


def test_summary_and_render():
    s = summary([ROW, BATT])
    assert s["screens_high"] == 1 and s["worst"] is ROW
    out = render("{{N_SCREENS_HIGH}}/{{N_SCREENS}} {{WORST}} {{BATT_MIN}}-{{BATT_MAX}} {{DATE}}",
                 [ROW, BATT], [], 2, "2026-11-29")
    assert out == "1/1 Samsung Galaxy A25 5G (50.8 %) 10-10 2026-11-29"
