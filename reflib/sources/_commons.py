"""Wikimedia Commons helper: category members + per-file machine-readable license via imageinfo/extmetadata."""
from __future__ import annotations
import re
from urllib.parse import quote

API = "https://commons.wikimedia.org/w/api.php"

# Commons extmetadata LicenseShortName -> our SPDX-ish label. Anything not here is skipped (unclear or NC/ND).
LICENSE_MAP = {
    "CC0": "CC0-1.0", "Public domain": "Public Domain", "PD": "Public Domain",
    "CC BY 2.0": "CC-BY-2.0", "CC BY 2.5": "CC-BY-2.5", "CC BY 3.0": "CC-BY-3.0", "CC BY 4.0": "CC-BY-4.0",
    "CC BY-SA 2.0": "CC-BY-SA-2.0", "CC BY-SA 2.5": "CC-BY-SA-2.5", "CC BY-SA 3.0": "CC-BY-SA-3.0", "CC BY-SA 4.0": "CC-BY-SA-4.0",
    "GFDL": None,  # GFDL alone is awkward for images; skip unless dual-licensed (handled below)
}


def category_members(http, category: str, limit: int = 200, types: str = "file") -> list[dict]:
    """Files directly in a category (no recursion, to keep curation tight)."""
    out, cont = [], {}
    while len(out) < limit:
        p = {"action": "query", "list": "categorymembers", "cmtitle": f"Category:{category}", "cmtype": types,
             "cmlimit": min(500, limit - len(out)), "format": "json", **cont}
        r = http.get_json(API, p)
        out += r.get("query", {}).get("categorymembers", [])
        cont = r.get("continue", {})
        if not cont:
            break
    return out


def search_files(http, query: str, limit: int = 50) -> list[dict]:
    p = {"action": "query", "list": "search", "srsearch": query, "srnamespace": 6, "srlimit": min(limit, 50), "format": "json"}
    return http.get_json(API, p).get("query", {}).get("search", [])


def file_info(http, titles: list[str], thumb_px: int = 800) -> list[dict]:
    """imageinfo for up to 50 File: titles -> list of dicts with url, mime, size, license, author, description."""
    res = []
    for i in range(0, len(titles), 50):
        chunk = titles[i:i + 50]
        p = {"action": "query", "prop": "imageinfo", "titles": "|".join(chunk),
             "iiprop": "url|size|mime|extmetadata|sha1", "iiurlwidth": thumb_px, "format": "json"}
        r = http.get_json(API, p)
        for pg in r.get("query", {}).get("pages", {}).values():
            ii = (pg.get("imageinfo") or [None])[0]
            if not ii:
                continue
            em = ii.get("extmetadata", {})
            g = lambda k: re.sub(r"<[^>]+>", "", (em.get(k, {}) or {}).get("value", "") or "").strip()
            short = g("LicenseShortName")
            lic = LICENSE_MAP.get(short)
            if lic is None and short.startswith("Public domain"):
                lic = "Public Domain"
            res.append({
                "title": pg["title"], "url": ii["url"], "mime": ii.get("mime", ""), "size": ii.get("size", 0),
                "width": ii.get("width"), "height": ii.get("height"), "thumburl": ii.get("thumburl"),
                "license_short": short, "license": lic, "license_url": g("LicenseUrl"),
                "author": g("Artist") or g("Credit"), "description": g("ImageDescription"),
                "page": f"https://commons.wikimedia.org/wiki/{quote(pg['title'].replace(' ', '_'))}",
                "sha1": ii.get("sha1"),
            })
    return res


def ext_of(info: dict) -> str:
    m = info["mime"]
    return {"image/svg+xml": "svg", "application/pdf": "pdf", "image/png": "png", "image/jpeg": "jpg",
            "image/gif": "gif", "image/tiff": "tif", "image/webp": "webp"}.get(m, info["url"].rsplit(".", 1)[-1].lower())


def clean_title(t: str) -> str:
    t = t.replace("File:", "", 1)
    return re.sub(r"\.(svg|png|jpe?g|pdf|gif|tiff?|webp)$", "", t, flags=re.I).replace("_", " ")
