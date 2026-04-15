"""SKU + filename generation — ported from EbayAutomation.gs."""
import re
from slugify import slugify

MAX_SKU_LEN = 50


def clean_segment(s: str, max_len: int) -> str:
    s = re.sub(r"[^a-zA-Z0-9\s-]", "", s or "")
    s = re.sub(r"\s+", "-", s).strip("-")
    return s[:max_len].rstrip("-")


def build_sku(seq: int, code: str, title: str) -> str:
    reserved = len(str(seq)) + 1 + len(code) + 1
    title_max = MAX_SKU_LEN - reserved
    title_clean = clean_segment(title, title_max)
    return f"{seq}_{code}_{title_clean}"


def build_filename(seq: int, artist: str, title: str, ext: str) -> str:
    artist_slug = slugify(artist or "artist", separator="-")
    title_slug = slugify(title or "untitled", separator="-")[:60]
    return f"{seq}_{artist_slug}_{title_slug}.{ext.lstrip('.')}"


CATEGORY_CODE = {
    "FRAMED": "FR",
    "PRINT": "PR",
    "DOLLAR": "DL",
    "ORIGINAL": "OR",
    "LETTERPRESS": "LP",
}


def determine_category(raw: str) -> str:
    if not raw:
        return "PRINT"
    u = raw.strip().upper()
    if "LETTERPRESS" in u:
        return "LETTERPRESS"
    if "ORIGINAL" in u:
        return "ORIGINAL"
    if "DOLLAR" in u:
        return "DOLLAR"
    if "NOT FRAMED" in u:
        return "PRINT"
    if "FRAMED" in u:
        return "FRAMED"
    return "PRINT"
