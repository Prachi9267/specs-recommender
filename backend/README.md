# Frame finder API (backend)

Python + FastAPI backend for the Frame finder website. It stores frames in SQLite,
tags shape, colour, material and size from product text, ranks frames against the
profile the website produces, builds brand search links, and stores feedback.

## Run it

    python -m venv .venv && .venv/bin/pip install -r requirements.txt
    .venv/bin/python -m app.importer data/sample_feed.csv --source sample   # SAMPLE data only
    .venv/bin/uvicorn app.main:app --reload

- `GET /health`: frame count
- `POST /match`: body = the profile JSON the website's "Copy profile" gives. Returns ranked `frames` and `shopLinks`
- `POST /feedback`: `{happy, comments, profile}`

## Where frame data comes from

Lenskart, Titan Eye+, Fastrack, John Jacobs and Ray-Ban are **not scraped**: Ray-Ban's and
Fastrack's terms forbid robots and data mining, and copying their content or images.
The site links to search results on those shops instead (`shopLinks`).

To add real products, import a feed you have the right to use (an official affiliate or
partner feed, or your own list) with `app.importer`. Refresh weekly by re-running the
import (a Render cron job or GitHub Action works). For the live try-on, a product image
can be cut out with `rembg` only if the feed's licence allows modifying images.

`data/sample_feed.csv` holds made-up SAMPLE frames with example.com links, for testing only.
