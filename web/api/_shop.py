"""Shared logic for the photo functions: get a product page's main photo, and pass
the photo through so the browser can cut out its background.

Only the five shops' sites (and their image hosts) are reached, one product page at a
time when someone views it, like a link preview. Results are cached by Vercel's edge.
"""
import html, json, re, urllib.parse, urllib.request

SHOP_DOMAINS = ("lenskart.com", "titaneyeplus.com", "fastrack.in", "johnjacobseyewear.com", "ray-ban.com")
IMAGE_DOMAINS = SHOP_DOMAINS + ("titan.co.in", "luxottica.com", "cdn.shopify.com", "akamaized.net", "cloudfront.net", "scene7.com")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
MAX_PAGE, MAX_IMG = 3_000_000, 6_000_000


def allowed(url, domains):
    try:
        u = urllib.parse.urlparse(url)
    except ValueError:
        return False
    host = (u.hostname or "").lower()
    return u.scheme == "https" and any(host == d or host.endswith("." + d) for d in domains)


def fetch(url, limit, accept):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept, "Accept-Language": "en-IN,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=12) as r:
        final = r.geturl()
        return final, r.headers.get("Content-Type", ""), r.read(limit + 1)[:limit]


def _meta(page, prop):
    for pat in (r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]*content=["\']([^"\']+)', r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\']%s["\']'):
        m = re.search(pat % re.escape(prop), page, re.I)
        if m:
            return html.unescape(m.group(1)).strip()
    return None


def _jsonld_images(page):
    out = []
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(block.strip())
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and "Product" in str(item.get("@type", "")):
                imgs = item.get("image") or []
                for im in imgs if isinstance(imgs, list) else [imgs]:
                    im = im.get("url") if isinstance(im, dict) else im
                    if isinstance(im, str) and im not in out:
                        out.append(im)
    return out


def _jsonld_image(page):
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(block.strip())
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and "Product" in str(item.get("@type", "")):
                img = item.get("image")
                if isinstance(img, list):
                    img = img[0] if img else None
                if isinstance(img, dict):
                    img = img.get("url")
                price = (item.get("offers") or {}) if isinstance(item.get("offers"), dict) else {}
                return img, price.get("price"), price.get("priceCurrency")
    return None, None, None


def preview(url):
    if not allowed(url, SHOP_DOMAINS):
        return 400, {"error": "not an allowed shop link"}
    final, _, body = fetch(url, MAX_PAGE, "text/html")
    page = body.decode("utf-8", "replace")
    img, price, cur = _jsonld_image(page)
    img = img or _meta(page, "og:image") or _meta(page, "twitter:image")
    if img:
        img = urllib.parse.urljoin(final, img)
    landed_home = urllib.parse.urlparse(final).path in ("", "/")
    imgs = [urllib.parse.urljoin(final, i) for i in ([img] if img else []) + _jsonld_images(page)]
    imgs += [urllib.parse.urljoin(final, html.unescape(m)) for m in re.findall(r'<meta[^>]+property=["\']og:image["\'][^>]*content=["\']([^"\']+)', page, re.I)]
    imgs = list(dict.fromkeys(i for i in imgs if allowed(i, IMAGE_DOMAINS)))[:6]
    return 200, {"image": img if img and allowed(img, IMAGE_DOMAINS) else None, "images": imgs, "title": _meta(page, "og:title"),
                 "price": price, "currency": cur, "finalUrl": final, "landedOnHome": landed_home}


def image(url):
    if not allowed(url, IMAGE_DOMAINS):
        return 400, "text/plain", b"not an allowed image host"
    _, ctype, body = fetch(url, MAX_IMG, "image/avif,image/webp,image/*")
    if not ctype.startswith("image/"):
        return 502, "text/plain", b"not an image"
    return 200, ctype, body
