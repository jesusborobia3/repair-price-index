from repair_index.changes import carry_over, diff, summarise
from repair_index.links import collect_urls, merge_status
from repair_index.site import changes_block


def row(brand="Apple", model="iPhone 16", part="screen", price="329.0", country="ES",
        kind="repair", date="2026-11-01"):
    return {"brand": brand, "model": model, "part": part, "price": price, "currency": "EUR",
            "country": country, "price_kind": kind,
            "source_url": "https://support.apple.com/es-es/iphone/repair", "captured_at": date}


def test_diff_reports_changes_additions_and_removals():
    old = [row(), row(model="iPhone 15", price="299.0"), row(part="battery", price="119.0")]
    new = [row(price="349.0"), row(part="battery", price="119.0"), row(model="iPhone 18", price="419.0")]
    ch = {(c["model"], c["change"]): c for c in diff(old, new, "2026-12-01")}
    assert set(ch) == {("iPhone 16", "changed"), ("iPhone 15", "removed"), ("iPhone 18", "added")}
    assert ch[("iPhone 16", "changed")]["delta_pct"] == "+6.1"
    assert ch[("iPhone 15", "removed")]["old_price"] == 299.0
    assert summarise(list(ch.values())) == {"added": 1, "removed": 1, "up": 1, "down": 0}


def test_diff_ignores_same_price_and_treats_country_move_as_new_row():
    assert diff([row()], [row(price="329")], "d") == []
    kinds = sorted(c["change"] for c in diff([row()], [row(country="IE")], "d"))
    assert kinds == ["added", "removed"]


def test_carry_over_keeps_failed_source_only():
    old = [row(), row(brand="Samsung", model="Galaxy S25")]
    new = [row(price="349.0")]
    kept = carry_over(old, new, ["samsung"])
    assert len(kept) == 2
    assert [r["price"] for r in kept if r["brand"] == "Apple"] == ["349.0"]
    assert carry_over(old, new, []) == new


def test_links_need_two_failures_in_a_row():
    urls = collect_urls({"a.csv": [{"source_url": "https://x.example/p"}, {"source_url": "http://insecure"}],
                         "b.csv": [{"url": "https://x.example/p"}]})
    assert urls == {"https://x.example/p": "a.csv b.csv"}
    first = merge_status([], {"https://x.example/p": 404}, urls, "d1")
    assert first[0]["broken"] == "no" and first[0]["fails"] == 1
    second = merge_status(first, {"https://x.example/p": 404}, urls, "d2")
    assert second[0]["broken"] == "yes"
    healed = merge_status(second, {"https://x.example/p": 200}, urls, "d3")
    assert healed[0]["fails"] == 0 and healed[0]["broken"] == "no"


def test_changes_block_escapes_and_lists_broken_links():
    c = diff([row()], [row(model="<b>X</b>", price="10")], "2026-12-01")
    links = [{"url": "https://x.example/p", "used_in": "a.csv", "status": "404", "fails": "2",
              "broken": "yes", "checked_at": "2026-12-01"}]
    html = changes_block(c, links)
    assert "<b>X</b>" not in html and "&lt;b&gt;" in html
    assert "no longer listed" in html and "failed twice" in html
    assert "No price has changed" in changes_block([], [])
