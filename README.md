# Jewelry Shop Lead Scraper

A Google Maps scraper that builds a lead list of US jewelry businesses that have a phone number but no official website. Built with Python, Selenium, BeautifulSoup and pandas.

> **Status: work in progress.** The working pipeline currently lives in
> `notebooks/google_maps_jewelry_scraper.ipynb`. It is being refactored into
> `src/jewelry_scraper/` with tests, and a July 2026 audit of the output found
> data-quality bugs that are being fixed (see [Data quality](#data-quality)).
> Items marked `TODO` are not done yet.

## What it produces

For every business found, the scraper records:

| Column | Meaning |
|---|---|
| `name` | Business name from the Maps listing |
| `phone` | Phone number shown on the listing |
| `address` | Full address |
| `website` | Website shown on the listing, if any |
| `has_real_website` | `False` if the website is empty or only a social-media page |
| `maps_link` | The listing URL (used as the unique ID) |

The deliverable for outreach is the filtered list of businesses where `has_real_website` is `False`, with name, phone and address.

## Results

| | July 7, 2026 run (before cleaning) | After cleaning |
|---|---|---|
| Businesses kept | 18,428 | TODO |
| Without a real website (lead list) | 3,999 | TODO |
| Skipped: closed / no phone / non-US / stale / error | TODO | TODO |

## How it works

1. Build search queries: 385 city entries × 4 search terms (`jewelry shop`, `jeweler`, `jewelry store`, `gold shop`) = 1,540 searches. The city list contains 7 alias pairs for the same place (for example `Saint Louis` and `St. Louis`), so about 28 of those searches repeat. TODO: clean the config.
2. For each search, open Google Maps, scroll the results panel 15 times, and collect listing URLs. Every 35 cities the script saves a checkpoint and waits 90 seconds.
3. Visit each listing and extract name, phone, address and website.
4. Skip listings that are permanently closed, have no phone number, are outside the US, or look inactive.
5. Mark whether the website is a real site or only a social page.
6. Export CSV (UTF-8 with BOM, so Excel opens it correctly) and Excel files.

Reliability features in the notebook: progress is saved every 50 listings and the run resumes from `jewelry_progress.csv`; Chrome restarts every 500 listings and after a timeout or crash; duplicate listings are removed by Maps URL.

## Data quality

I audited the July 7 output files. Findings, and what is being done about each:

| Finding | Count | Status |
|---|---|---|
| Missing values written as the text `"nan"` (phone / address / name) | 236 / 426 / 4 | TODO: fix in `clean.py` |
| Lead-list rows (final file) with no phone / no address | 114 / 129 of 3,999 | TODO: the "skip no phone" rule is not holding |
| Website filter uses substring matching (`x.com` matches `jewelrybox.com`). Rows classified as "no real website" whose host is not an exact social domain | 159 of 3,999, for example `fastfix.com`, `tjmaxx.tjx.com`, `rolex.com` | TODO: match on the exact domain |
| Non-US or malformed phone numbers kept (`+420`, `+52`, `+1 0000000`) | a few | TODO |
| Same name and address under different Maps URLs | 136 | TODO: de-duplicate on more than the URL |
| Junk names (`G`, `Jj`) and non-jewelry businesses (pawn shops) | TODO: count | TODO |

**The stale-listing filter was wrong.** It skipped a business if *any* review on the page said "5 or more years ago", not if the *most recent* review was old. I manually reviewed 20 random skipped listings: 17 were still active, 1 was closed, 2 were unsure. The rule is being rewritten to use the most recent review date, or removed. TODO: record the result of the fix here.

## Repository layout

This is the layout today. The target layout (a `src/jewelry_scraper/` package with `parse`, `clean`, `validate`, `storage`, `export` and `cli` modules, plus `tests/`) is in progress.

```text
jewelry-shop-scraper/
├── config/
│   ├── cities.json
│   └── search_terms.json
├── data/
│   └── sample/            # TODO: real sample rows
├── docs/
│   └── screenshots/
├── notebooks/
│   └── google_maps_jewelry_scraper.ipynb   # the working pipeline
├── src/                   # in progress, not runnable yet
├── known_limitations.md
├── requirements.txt
└── README.md
```

## Setup

```bash
git clone https://github.com/priyansh1211/jewelry-shop-scraper.git
cd jewelry-shop-scraper
python -m venv .venv
pip install -r requirements.txt
```

TODO: confirm the Python version, and confirm `requirements.txt` installs cleanly in a new environment (it currently lacks `openpyxl`, which Excel export needs).

Configuration: edit `config/cities.json` and `config/search_terms.json`. The scraper searches every city with every term.

## Limitations

- It depends on Google Maps' current page structure. A layout change can break the selectors.
- Long runs can trigger CAPTCHAs or rate limiting. Checkpoints and restarts reduce the damage but do not prevent it.
- The results panel loads as you scroll. A fixed number of scrolls can miss businesses in large cities.
- Businesses with no public phone number are excluded by design.
- A business that only has a Facebook or Instagram page counts as having no website.

More detail in [known_limitations.md](known_limitations.md).

## Legal and ethical note

Google's terms of service restrict automated scraping of Maps content. This project was built for learning and as a portfolio sample. Anyone running it is responsible for complying with the terms of the sites they scrape and with local law. The sample data in this repository is deliberately small.

## Roadmap

- Move the notebook into a tested package with a command-line entry point
- Validation step that records a reason for every rejected row
- Structured logging and retries
- Playwright version (planned as a separate project)

## Author

Priyansh Bhatt. Built as part of a web scraping portfolio.
