"""Turn a product's name and description into tags the matcher understands.

Style ids match the website's styles: rect, square, round, oval, cateye,
aviator, geo, browline, rimless, oversize.
"""
import re

STYLE_WORDS = {
    "cateye": ["cat eye", "cat-eye", "cateye", "butterfly"],
    "aviator": ["aviator", "pilot", "teardrop"],
    "browline": ["browline", "clubmaster", "brow line", "half-rim top"],
    "geo": ["hexagon", "hexagonal", "octagon", "geometric", "polygon", "pentagon"],
    "rimless": ["rimless", "frameless", "semi-rimless", "half rim", "half-rim", "drill mount"],
    "oversize": ["oversized", "oversize", "xl ", "extra large", "chunky"],
    "round": ["round", "circle", "circular", "panto", "p3"],
    "oval": ["oval"],
    "square": ["square", "wayfarer", "d-frame", "d frame", "keyhole"],
    "rect": ["rectangle", "rectangular", "narrow"],
}
# Checked in this order so "cat-eye" wins over "round", "oversized square" keeps both.
STYLE_ORDER = ["cateye", "aviator", "browline", "geo", "rimless", "oversize", "round", "oval", "square", "rect"]

COLOUR_WORDS = {
    # colour name: (family, words)
    "tortoise": ("warm", ["tortoise", "tortoiseshell", "havana", "demi", "turtle"]),
    "gold": ("warm", ["gold", "brass"]),
    "brown": ("warm", ["brown", "chocolate", "coffee", "caramel", "walnut"]),
    "honey": ("warm", ["honey", "amber", "cognac", "whiskey"]),
    "olive": ("warm", ["olive", "khaki", "moss"]),
    "orange": ("warm", ["orange", "coral", "peach", "rust"]),
    "yellow": ("warm", ["yellow", "mustard"]),
    "red": ("warm", ["red", "cherry"]),
    "black": ("cool", ["black", "matte black", "jet"]),
    "silver": ("cool", ["silver", "chrome", "steel"]),
    "gunmetal": ("cool", ["gunmetal", "gun metal", "graphite"]),
    "grey": ("cool", ["grey", "gray", "slate", "smoke"]),
    "blue": ("cool", ["blue", "navy", "cobalt", "indigo"]),
    "purple": ("cool", ["purple", "violet", "plum", "lilac", "lavender"]),
    "pink": ("cool", ["pink", "fuchsia", "magenta"]),
    "burgundy": ("cool", ["burgundy", "wine", "berry", "maroon"]),
    "green": ("neutral", ["green", "emerald", "teal", "jade"]),
    "clear": ("neutral", ["clear", "crystal", "transparent"]),
    "rose gold": ("neutral", ["rose gold"]),
    "champagne": ("neutral", ["champagne", "nude", "beige", "blush"]),
    "white": ("neutral", ["white", "ivory", "cream"]),
}

MATERIAL_WORDS = {
    "metal": ["metal", "titanium", "stainless", "steel", "wire"],
    "acetate": ["acetate", "plastic", "tr90", "tr-90", "nylon", "bio-acetate"],
}


def _has(text, word):
    return re.search(r"(?<![a-z])" + re.escape(word.strip()) + r"(?![a-z])", text) is not None


def tag_styles(text):
    t = text.lower()
    found = [s for s in STYLE_ORDER if any(_has(t, w) for w in STYLE_WORDS[s])]
    if "rimless" in found and ("semi" in t or "half" in t):
        pass  # semi-rimless still counts as light, keep it
    return found


def tag_colours(text):
    t = text.lower()
    out = []
    for name, (family, words) in COLOUR_WORDS.items():
        if any(_has(t, w) for w in words):
            out.append({"name": name, "family": family})
    # "rose gold" also matched "gold": keep only the more specific one
    names = {c["name"] for c in out}
    if "rose gold" in names:
        out = [c for c in out if c["name"] != "gold"]
    return out


def tag_material(text):
    t = text.lower()
    for m in ("metal", "acetate"):
        if any(_has(t, w) for w in MATERIAL_WORDS[m]):
            return m
    return None


def tag_size(text, lens_mm=None):
    """small / medium / large from a lens width in mm, or from words."""
    if lens_mm is None:
        m = re.search(r"(?<!\d)(4[4-9]|5[0-9]|6[0-2])\s*[-x×□/ ]\s*(?:1[4-9]|2[0-4])", text)
        m = m or re.search(r"lens(?: width)?[:\s]*(4[4-9]|5[0-9]|6[0-2])\s*mm", text.lower())
        if m:
            lens_mm = int(m.group(1))
    if lens_mm:
        return "small" if lens_mm <= 50 else "medium" if lens_mm <= 53 else "large"
    t = text.lower()
    if any(_has(t, w) for w in ["narrow", "petite", "small"]):
        return "small"
    if any(_has(t, w) for w in ["wide", "large", "xl", "oversized"]):
        return "large"
    return None


def tag_product(name, description=""):
    text = f"{name} {description}"
    return {
        "styles": tag_styles(text),
        "colours": tag_colours(text),
        "material": tag_material(text),
        "size": tag_size(text),
    }
