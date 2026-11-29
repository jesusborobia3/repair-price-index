# repair-price-index

Official screen and battery repair prices for phones sold in the EU, collected from each maker's own pricing page, with the source and the date of every number.

The goal is a single table that shows how much an official repair costs as a share of the phone's launch price. The EU Right to Repair Directive (2024/1799) asks for a "reasonable" price but sets no figure, and France's ADEME found people stop repairing once the cost goes above 20-30 % of the price of the device.

**Status:** pieces 1 and 2a of 5 (repair prices and launch prices). There is no website yet.

## Sources (captured 2026-11-29)

| Brand | Where the price comes from | Country | Kind | Models |
|---|---|---|---|---|
| Apple | JSON behind the price widget on [support.apple.com/es-es/iphone/repair](https://support.apple.com/es-es/iphone/repair) | ES | repair, labour included | 32 |
| Samsung | JSON behind the price checker on [samsung.com/ie](https://www.samsung.com/ie/support/mobile-devices/how-much-will-it-cost-to-repair-my-phone-screen/) | IE | recommended repair price | 124 screens, 44 batteries |
| OnePlus | API behind [oneplus.com/es/support/repair-pricing](https://www.oneplus.com/es/support/repair-pricing/details) | ES | spare part only | 25 |
| Fairphone | Comparison table on [shop.fairphone.com/spare-parts](https://shop.fairphone.com/spare-parts) | EU | spare part (DIY) | 1 |

`price_kind` matters. A `repair` price includes labour, while a `part` price is only the component. Only compare like with like.

Google, Xiaomi and Motorola don't publish a machine-readable price list yet. They're on the list for piece 2, where prices get captured by hand with their URL and date.

## Repair cost as a share of the launch price

`data/launch_prices.csv` holds the launch price of 39 phones from 2023-2026, each taken from the maker's own press release (Spanish newsroom for Apple and Samsung, the Fairphone press kit for the Fairphone 5). It's the cheapest configuration, at launch. `build_index.py` joins it with the repair prices and writes `data/index.csv`.

First results (2026-11-29, 62 model/part pairs):

- Batteries are cheap everywhere: 6-15 % of the launch price.
- Screens are not. 22 of 39 screens cost more than 30 % of the phone. The worst are the budget Samsungs (Galaxy A25 5G at 51 %, A26 5G at 50 %) and the iPhone Duo inner screen (49 %).
- Samsung's flagship S series stays under 20 %. Every iPhone from the 16 on except the 18 Pro is above 30 %.

Caveat: Samsung's repair prices are Irish (the Spanish checker returns 404) and its launch prices are Spanish. Both are in euros, but the countries differ.

## Use

```bash
python3 fetch.py                # all sources -> data/prices.csv and data/prices.json
python3 fetch.py --only apple   # just one
python3 build_index.py          # data/index.csv (no network)
python3 -m pytest -q            # parsers are tested against saved fixtures
```

Columns: `brand, model, part (screen | screen_outer | battery), price, currency, country, price_kind, source_url, captured_at`.

## Rules

- Only official prices from the maker's own site. No third-party repair shops.
- Every row keeps its source URL and capture date. Prices change, and the date tells you how old a number is.
- No images or text are copied, only the prices.

## License

Code: MIT. Data: CC BY 4.0. Cite the maker's page listed in `source_url`.
