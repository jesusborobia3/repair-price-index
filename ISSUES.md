# Good first issues

Open each one with the label `good first issue`.

## 1. Pixel prices by hand from Google's repair estimator

Google's [repair cost estimator](https://store.google.com/es/repair-cost-estimator) only shows a price
after you pick a model. Pick each Pixel from the 8 on, note the screen and battery price, and add one row
per price to `data/manual.csv` with the estimator URL and the date you saw it. `build_index.py` checks
every row. Then add the launch prices to `data/launch_prices.csv` from Google's own blog or store page.

## 2. Find the call behind Google's estimator

Same page as issue 1, but for a script: open the browser dev tools, pick a model, and look for the
request that returns the price. If it's a plain GET or POST without a captcha or login, add a
`google` source to `fetch.py` with a saved fixture in `tests/fixtures/` and a parser test, like the
OnePlus one. If it needs a token you can't get without a browser session, write that in the issue and
we keep the manual rows.

## 3. Xiaomi prices by hand

[mi.com/es/support/spare-parts-price](https://www.mi.com/es/support/spare-parts-price/) shows prices
in a browser, but its API answers scripts with a reCAPTCHA. This project won't get around that. If you
can see the page, copy the screen and battery price of the Xiaomi 14/15 and Redmi Note 13/14 into
`data/manual.csv` with the URL and date.

## 4. More Samsung countries

Only the Irish checker works (`samsung.com/es`, `/de` and `/nl` return 404). Look for the same price
checker on other EU Samsung sites (`/fr`, `/it`, `/at`, `/be`…). If one exists, find the JSON behind
it and add the country as a second Samsung source, keeping `country` per row.

## 5. OnePlus 11 and later

The OnePlus API stops at the 10 Pro and the Open. Check whether newer models appear under another
`machineClassify` category or on another EU OnePlus site, and add them.

## 6. Launch prices for older models

`data/launch_prices.csv` covers 2023-2026. Repair prices exist for older iPhones (11 on) and Galaxy
models. Add their launch price from the maker's own press release (Spanish newsroom for Apple and
Samsung if possible, same country as the repair price otherwise) so they show up in the index.
