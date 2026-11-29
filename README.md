# repair-price-index

Official screen and battery repair prices for phones sold in the EU, collected from each maker's own pricing page, with the source and the date of every number.

The goal is a single table that shows how much an official repair costs as a share of the phone's launch price. The EU Right to Repair Directive (2024/1799) asks for a "reasonable" price but sets no figure, and France's ADEME found people stop repairing once the cost goes above 20-30 % of the price of the device.

**Status:** ready to launch (repair prices, launch prices, brand coverage, a static website in `site/` and a monthly update). See `LAUNCH.md` and `ISSUES.md`.

## Sources (captured 2026-11-29)

| Brand | Where the price comes from | Country | Kind | Models |
|---|---|---|---|---|
| Apple | JSON behind the price widget on [support.apple.com/es-es/iphone/repair](https://support.apple.com/es-es/iphone/repair) | ES | repair, labour included | 32 |
| Samsung | JSON behind the price checker on [samsung.com/ie](https://www.samsung.com/ie/support/mobile-devices/how-much-will-it-cost-to-repair-my-phone-screen/) | IE | recommended repair price | 124 screens, 44 batteries |
| OnePlus | API behind [oneplus.com/es/support/repair-pricing](https://www.oneplus.com/es/support/repair-pricing/details) | ES | spare part only | 25 |
| Fairphone | Comparison table on [shop.fairphone.com/spare-parts](https://shop.fairphone.com/spare-parts) | EU | spare part (DIY) | 1 |

`price_kind` matters. A `repair` price includes labour, while a `part` price is only the component. Only compare like with like.

## Which brands publish their prices

`data/coverage.csv` records, for each brand, whether an official repair price is public and how you can get it. That's a finding in itself:

| Brand | Access | What happens |
|---|---|---|
| Apple, Samsung, OnePlus | `api` | A JSON file or API sits behind the price page, so a script can read it |
| Fairphone | `html` | The prices are in the page |
| Google | `interactive` | [The estimator](https://store.google.com/es/repair-cost-estimator) lists 25 Pixels, but a price only shows up after you pick a model. The call behind it hasn't been found yet |
| Xiaomi | `captcha` | [The price page](https://www.mi.com/es/support/spare-parts-price/) exists, but its API answers every request with a reCAPTCHA challenge. Only a person in a browser can read the prices. This project won't try to get around that |
| Motorola | `none` | No official repair price page on motorola.com/es or [its support site](https://es-es.support.motorola.com/). Official parts are sold through iFixit |

## Adding prices by hand

For the brands a script can't read, add rows to `data/manual.csv`. It uses the same columns as `prices.csv`. Each row needs an `https://` link to the maker's own page and the date you saw the price. `build_index.py` checks every row and stops if something is wrong. When a price was also fetched automatically, the fetched one wins.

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
python3 build_site.py           # site/index.html + site/data/*.csv (no network)
python3 -m pytest -q            # parsers are tested against saved fixtures
```

Columns: `brand, model, part (screen | screen_outer | battery), price, currency, country, price_kind, source_url, captured_at`.

## Rules

- Only official prices from the maker's own site. No third-party repair shops.
- Every row keeps its source URL and capture date. Prices change, and the date tells you how old a number is.
- No images or text are copied, only the prices.

## Related

- [phone-repair-watch](https://github.com/jesusborobia3/phone-repair-watch): which phone brands give working repair links in EPREL.

## License

Code: MIT. Data: CC BY 4.0. Cite the maker's page listed in `source_url`.

## Monthly update

`.github/workflows/monthly.yml` runs on the 1st of every month (and by hand from the Actions tab):

1. `fetch.py` downloads the prices again. If a source fails, its previous prices stay in `prices.csv` with their old `captured_at` date, and the source is listed in `data/status.json`. Every price that went up, went down, appeared or disappeared since the last run is appended to `data/changes.csv`.
2. `check_links.py` checks each source link once (HEAD, then GET). A link counts as broken after two failed runs in a row. Results go to `data/links.csv`.
3. `build_index.py` and `build_site.py` rebuild the table and the "What changed" section, and the site is published on GitHub Pages.
4. If a source failed or a link broke, the workflow opens one issue (it doesn't open a new one while that issue is still open).

To run the same thing locally:

```
python3 fetch.py && python3 check_links.py && python3 build_index.py && python3 build_site.py
```
