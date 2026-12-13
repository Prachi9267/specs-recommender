"""Rank catalogue frames against a profile from the website."""

SHOPS = [("Lenskart", "lenskart.com"), ("Titan Eye+", "titaneyeplus.com"), ("Fastrack", "fastrack.in"),
         ("John Jacobs", "johnjacobseyewear.com"), ("Ray-Ban", "ray-ban.com")]
STYLE_WORDS = {"rect": "rectangle", "square": "thick square", "round": "round", "oval": "oval", "cateye": "cat eye",
               "aviator": "aviator", "geo": "hexagon geometric", "browline": "browline", "rimless": "rimless",
               "oversize": "oversized"}


def score(frame, p):
    styles = p.get("recommendedStyles") or []
    s, why = 0.0, []
    for i, st in enumerate(styles):
        if st in frame["styles"]:
            s += 6 - 2 * i; why.append(f"{STYLE_WORDS.get(st, st)} shape"); break
    fam = p.get("undertone")
    if fam:
        fams = {c["family"] for c in frame["colours"]}
        if fam in fams: s += 2; why.append(f"{fam}-toned colour")
        elif "neutral" in fams: s += 1
        elif fams and fam != "neutral": s -= 1
    wanted = {c.lower() for c in p.get("recommendedColours") or []}
    if any(c["name"] in w or w in c["name"] for c in frame["colours"] for w in wanted):
        s += 1.5; why.append("one of your colours")
    if p.get("frameSize") and frame.get("size"):
        s += 1 if frame["size"] == p["frameSize"] else -1.5
    if p.get("material") in ("metal", "acetate") and frame.get("material") == p["material"]:
        s += 1
    if (p.get("catalogueFilter") or {}).get("excludeRimless") and "rimless" in frame["styles"]:
        s -= 5
    return s, why


def match(frames, profile, limit=12):
    ranked = []
    for f in frames:
        s, why = score(f, profile)
        if s > 0:
            ranked.append({**f, "score": round(s, 2), "why": why})
    ranked.sort(key=lambda f: -f["score"])
    return ranked[:limit]


def shop_links(style, colour=""):
    from urllib.parse import quote_plus
    q = f"{STYLE_WORDS.get(style, style)} {colour} eyeglasses".replace("  ", " ").strip()
    return [{"shop": n, "url": "https://www.google.com/search?q=" + quote_plus(f"site:{d} {q}")} for n, d in SHOPS]
