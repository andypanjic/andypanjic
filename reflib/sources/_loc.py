"""Library of Congress JSON API helper (HABS/HAER/HALS measured drawings are public domain)."""
from __future__ import annotations

SEARCH = "https://www.loc.gov/pictures/search/"   # legacy P&P endpoint, supports fo=json
LOC = "https://www.loc.gov"


def search(http, q: str, collection: str = "hh", pages: int = 1, per_page: int = 50) -> list[dict]:
    """Search loc.gov (format=photos, print & photographs). Returns item dicts from the JSON API."""
    out = []
    for sp in range(1, pages + 1):
        p = {"q": q, "fo": "json", "c": per_page, "sp": sp, "fa": f"partof:{collection}" if collection else None}
        p = {k: v for k, v in p.items() if v is not None}
        r = http.get_json(f"{LOC}/collections/historic-american-buildings-landscapes-and-engineering-records/", p)
        out += r.get("results", [])
        if not r.get("pagination", {}).get("next"):
            break
    return out


def item(http, item_url: str) -> dict:
    """Full item record incl. resources[].files[] (TIFF/GIF/JPEG per sheet)."""
    url = item_url.rstrip("/") + "/"
    return http.get_json(url, {"fo": "json"})


def best_files(rec: dict) -> list[dict]:
    """Flatten resources -> files, keeping the largest JPEG and any TIFF per sheet."""
    out = []
    for res in rec.get("resources", []):
        for sheet in res.get("files", []):
            jpgs = [f for f in sheet if f.get("mimetype") == "image/jpeg"]
            tifs = [f for f in sheet if f.get("mimetype") == "image/tiff"]
            if jpgs:
                big = max(jpgs, key=lambda f: f.get("width", 0) or 0)
                out.append({"jpeg": big, "tiff": tifs[0] if tifs else None, "all": sheet})
    return out
