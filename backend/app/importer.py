"""Load frames from a product feed file (CSV or JSON) into SQLite.

Use this with data you have the right to use: an official affiliate/partner
feed, a brand's published catalogue export, or your own list. The website never
scrapes shops whose terms forbid it.

CSV/JSON fields: name, url (required); brand, price, currency, image_url,
description, lens_mm, styles, colours, material, size (optional). Missing
styles/colours/material/size are guessed from name + description.

    python -m app.importer feed.csv --source my-feed
"""
import argparse, csv, json, sys
from . import db
from .tagging import tag_product, tag_size, COLOUR_WORDS


def normalise(row, source):
    if not row.get("name") or not row.get("url"):
        return None
    tags = tag_product(row["name"], row.get("description", ""))
    styles = row.get("styles") or tags["styles"]
    if isinstance(styles, str):
        styles = [s.strip() for s in styles.replace(";", ",").split(",") if s.strip()]
    colours = row.get("colours") or tags["colours"]
    if isinstance(colours, str):
        colours = [{"name": c.strip().lower(), "family": COLOUR_WORDS.get(c.strip().lower(), ("neutral",))[0]}
                   for c in colours.replace(";", ",").split(",") if c.strip()]
    size = row.get("size") or (tag_size("", int(row["lens_mm"])) if row.get("lens_mm") else tags["size"])
    price = row.get("price")
    try:
        price = float(price) if price not in (None, "") else None
    except ValueError:
        price = None
    return {"source": source, "name": row["name"].strip(), "brand": row.get("brand"), "price": price,
            "currency": row.get("currency"), "url": row["url"].strip(), "image_url": row.get("image_url"),
            "styles": styles, "colours": colours, "material": row.get("material") or tags["material"], "size": size}


def load_rows(path):
    if path.endswith(".json"):
        with open(path) as f:
            data = json.load(f)
        return data if isinstance(data, list) else data.get("frames", [])
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("path"); ap.add_argument("--source", required=True); ap.add_argument("--db")
    a = ap.parse_args(argv)
    con = db.connect(a.db)
    n = skipped = 0
    for row in load_rows(a.path):
        f = normalise(row, a.source)
        if f:
            db.upsert_frame(con, f); n += 1
        else:
            skipped += 1
    con.commit()
    print(f"imported {n} frames, skipped {skipped}")


if __name__ == "__main__":
    sys.exit(main())
