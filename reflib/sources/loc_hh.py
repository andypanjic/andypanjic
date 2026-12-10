"""Library of Congress HABS / HAER / HALS measured drawings (public domain, NPS-created).

API notes: 20 req/min on the JSON API, 150/min on tile.loc.gov; exceeding -> 1 h block. We stay ~1 req/s and
rely on the disk cache. Config entries pick a program, a query/facets and how many sheets per survey to keep.
"""
from __future__ import annotations
import logging
import re

from ..items import Candidate

SOURCE = "loc_hh"
DOMAINS = ["aec", "landscape", "construction"]
log = logging.getLogger("reflib.loc_hh")
COLL = "https://www.loc.gov/collections/historic-american-buildings-landscapes-and-engineering-records/"
PROGRAM_FACET = {
    "HABS": "contributor:historic+american+buildings+survey",
    "HAER": "contributor:historic+american+engineering+record",
    "HALS": "contributor:historic+american+landscapes+survey",
}
RIGHTS = "https://www.loc.gov/rr/print/res/114_habs.html"


def _search(http, program: str, q: str | None, extra_facets: list[str], page: int, per_page: int = 50):
    fa = "|".join([PROGRAM_FACET[program], "online-format:image", *extra_facets])
    params = {"fo": "json", "c": per_page, "sp": page, "fa": fa, "at": "results,pagination"}
    if q:
        params["q"] = q
    return http.get_json(COLL, params)


def _drawing_count(item: dict) -> int:
    for m in item.get("medium", []) or []:
        mm = re.search(r"Measured Drawing\(s\):\s*(\d+)", m)
        if mm:
            return int(mm.group(1))
    return 0


def _sheets(rec: dict):
    """Yield (sheet_no, jpeg_1024_url, jpeg_640_url, tiff_url) for the drawings resource."""
    for res in rec.get("resources", []):
        if "sheet" not in (res.get("url") or "") and "Drawings" not in (res.get("caption") or ""):
            continue
        for n, sheet in enumerate(res.get("files", []), start=1):
            by = {}
            for f in sheet:
                u = f.get("url", ""); mt = f.get("mimetype", "")
                if mt == "image/tiff": by["tif"] = u
                elif u.endswith("v.jpg"): by["v"] = u
                elif u.endswith("r.jpg"): by["r"] = u
            if by.get("v") or by.get("r"):
                yield n, by.get("v") or by.get("r"), by.get("r"), by.get("tif")


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for spec in cfg.get("queries", []):
        program, domain = spec["program"], spec["domain"]
        taken, page = 0, 1
        want = int(spec.get("take", 8))
        while taken < want and page <= int(spec.get("max_pages", 3)) and ctx.remaining(domain) > 0:
            r = _search(ctx.http, program, spec.get("q"), spec.get("facets", []), page)
            results = r.get("results", [])
            if not results:
                break
            for it in results:
                if taken >= want:
                    break
                nd = _drawing_count(it)
                if nd < int(spec.get("min_sheets", 1)):
                    continue
                item_url = it.get("id") or it.get("url")
                if not item_url or ctx.seen(item_url):
                    continue
                rec = ctx.http.get_json(item_url.rstrip("/") + "/", {"fo": "json"})
                item = rec.get("item", {})
                call = item.get("call_number", [""])[0] if isinstance(item.get("call_number"), list) else item.get("call_number", "")
                title = (item.get("title") or it.get("title") or "").strip().rstrip(".")
                sheets = list(_sheets(rec))
                if not sheets:
                    continue
                pick = spec.get("sheets", [1])
                for sheet_no, url_big, url_small, tif in sheets:
                    if sheet_no not in pick and pick != "all":
                        continue
                    stitle = f"{title} — sheet {sheet_no} of {len(sheets)} ({call})"
                    yield Candidate(
                        title=stitle, domain=domain, subtype=spec["subtype"], source_name=f"Library of Congress ({program})",
                        source_url=item_url, license="Public Domain (US Government work)", license_url=RIGHTS,
                        author=f"{program}, National Park Service / Library of Congress", file_url=url_big, format="jpg",
                        pattern=spec.get("pattern", "plan"), scale=spec.get("scale", "building"),
                        applies_to=list(spec.get("applies_to", [])),
                        notes=spec.get("note", f"{program} measured drawing; documentary-quality linework and sheet layout."),
                        attribution_text=f'"{title}", {program} {call}, Library of Congress Prints & Photographs Division, public domain, {item_url}',
                        extra={"tiff": tif},
                    )
                taken += 1
            if not r.get("pagination", {}).get("next"):
                break
            page += 1
