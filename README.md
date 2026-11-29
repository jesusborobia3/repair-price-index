# repair-price-index

Official screen and battery repair prices for phones sold in the EU, collected from each maker's own pricing page, with the source and the date of every number.

The goal is a single table that shows how much an official repair costs as a share of the phone's launch price. The EU Right to Repair Directive (2024/1799) asks for a "reasonable" price but sets no figure, and France's ADEME found people stop repairing once the cost goes above 20-30 % of the price of the device.

**Status:** piece 1 of 5 (data collection). There is no website yet.

## Sources (captured 2026-11-29)

| Brand | Where the price comes from | Country | Kind | Models |
|---|---|---|---|---|
| Apple | JSON behind the price widget on [support.apple.com/es-es/iphone/repair](https://support.apple.com/es-es/iphone/repair) | ES | repair, labour included | 32 |
| Samsung | JSON behind the price checker on [samsung.com/ie](https://www.samsung.com/ie/support/mobile-devices/how-much-will-it-cost-to-repair-my-phone-screen/) | IE | recommended repair price | 124 screens, 44 batteries |
| OnePlus | API behind [oneplus.com/es/support/repair-pricing](https://www.oneplus.com/es/support/repair-pricing/details) | ES | spare part only | 25 |
| Fairphone | Comparison table on [shop.fairphone.com/spare-parts](https://shop.fairphone.com/spare-parts) | EU | spare part (DIY) | 1 |

`price_kind` matters. A `repair` price includes labour, while a `part` price is only the component. Only compare like with like.

Google, Xiaomi and Motorola don't publish a machine-readable price list yet. They're on the list for piece 2, where prices get captured by hand with their URL and date.

## Use

```bash
python3 fetch.py                # all sources -> data/prices.csv and data/prices.json
python3 fetch.py --only apple   # just one
python3 -m pytest -q            # parsers are tested against saved fixtures
```

Columns: `brand, model, part (screen | screen_outer | battery), price, currency, country, price_kind, source_url, captured_at`.

## Rules

- Only official prices from the maker's own site. No third-party repair shops.
- Every row keeps its source URL and capture date. Prices change, and the date tells you how old a number is.
- No images or text are copied, only the prices.

## License

Code: MIT. Data: CC BY 4.0. Cite the maker's page listed in `source_url`.
