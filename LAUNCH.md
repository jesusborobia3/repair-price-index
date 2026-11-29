# Launch checklist

Target: public repo `repair-price-index` on the project's GitHub account, site on GitHub Pages
(`https://<account>.github.io/repair-price-index/`).

## Before the first push

- [x] `python3 -m pytest -q` green (37 tests).
- [x] `python3 fetch.py` ran with no failed source (`data/status.json`: 298 rows, `failed_sources: []`).
- [x] `python3 check_links.py`: 28 links, 0 broken (second pass 2026-11-29; the old Motorola URL was a real 404 and was replaced).
- [x] Every launch price cites the maker's own press release; every repair price the maker's own page.
- [x] `python3 build_index.py && python3 build_site.py` rebuilds `site/` with no network.

## Publish

1. Create the empty public repo, push `main`.
2. Settings → Pages → Source: **GitHub Actions**. Run the "monthly" workflow once by hand
   (Actions → monthly → Run workflow) so Pages gets deployed.
   If the push is rejected because the token lacks the *Workflows* permission, push without
   `.github/workflows/`, publish a `gh-pages` branch with the contents of `site/` and note it in
   the approvals file. The monthly update then waits until the permission is added.
3. `curl -sI https://<account>.github.io/repair-price-index/` returns 200; `data/index.csv` too.
4. Open the issues in `ISSUES.md` with the label `good first issue`.
5. Cross-link: add a "Related" line to the `phone-repair-watch` README (it measures whether brands
   *declare* repair info in EPREL; this one measures what the repair *costs*), once both exist.

## Repo settings

- Description: "Official screen and battery repair prices for phones in the EU, as a share of the launch price. Sourced and dated, updated monthly."
- Topics: `right-to-repair`, `open-data`, `smartphones`, `repair`, `eu`, `ecodesign`, `csv`.
- Website: the Pages URL.

## Facts for posts (as of 2026-11-29)

- 298 official prices from 4 makers (Apple ES, Samsung IE, OnePlus ES, Fairphone EU), each with URL and date.
- 39 phones from 2023-2026 with a launch price from the maker's own press release; 62 model/part pairs.
- Screens: 22 of 39 cost more than 30 % of the launch price, 6 are in the 20-30 % band, 11 below 20 %.
- Worst: Galaxy A25 5G screen 154 € on a 299 € phone (51 %), A26 5G 149 € / 299 € (50 %),
  iPhone Duo inner screen 1,149 € / 2,339 € (49 %), A36 5G 169 € / 379 € (45 %), iPhone 17 405 € / 959 € (42 %).
- Galaxy S24-S26 screens stay under 20 %. Every iPhone from the 16 on is above 30 % except the 18 Pro (28 %).
- Batteries: 6-15 % everywhere.
- Coverage: Google only shows prices inside an interactive estimator, Xiaomi's price API answers with a
  reCAPTCHA, Motorola publishes no repair prices.
- Threshold: ADEME found people stop repairing above 20-30 % of the device price. The EU Right to Repair
  Directive (2024/1799) asks for a "reasonable" price with no figure.

Wording rule: "the maker's page lists X". Never "maker X overcharges" or "breaks the law".
Caveat to repeat every time: Samsung repair prices are Irish, its launch prices Spanish (both EUR);
`repair` includes labour, `part` doesn't.
