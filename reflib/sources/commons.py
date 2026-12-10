"""Wikimedia Commons: curated categories from config.yaml -> per-file license filter -> SVG/PDF preferred.

config.yaml:
  sources:
    commons:
      cap: 60
      categories:
        - {category: Gantt_charts, domain: construction, subtype: schedule, pattern: timeline, scale: n/a,
           applies_to: [scheduling], take: 6, prefer: [svg, png], note: "..."}
"""
from __future__ import annotations
import logging
import time

from ..items import Candidate
from . import _commons as C

SOURCE = "commons"
DOMAINS = ["construction", "aec", "qsr", "design", "landscape", "maps", "diagrams", "workflow", "people"]
log = logging.getLogger("reflib.commons")
FORMAT_RANK = {"svg": 0, "pdf": 1, "png": 2, "jpg": 3, "gif": 4, "tif": 5, "webp": 6}


def _with_backoff(fn, *a, **k):
    for i in range(5):
        try:
            return fn(*a, **k)
        except Exception as e:  # noqa: BLE001
            if "429" in str(e) and i < 4:
                wait = 35 * (i + 1)
                log.warning("Commons 429; sleeping %ss", wait); time.sleep(wait); continue
            raise


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for spec in cfg.get("categories", []):
        if ctx.remaining(spec["domain"]) <= 0:
            continue
        cat = spec["category"]
        members = _with_backoff(C.category_members, ctx.http, cat, limit=int(spec.get("scan", 120)))
        if spec.get("search"):
            members += _with_backoff(C.search_files, ctx.http, spec["search"], limit=50)
        titles = [m["title"] for m in members if m["title"].startswith("File:")]
        if not titles:
            log.info("no files in Category:%s", cat); continue
        infos = _with_backoff(C.file_info, ctx.http, titles[:150])
        prefer = spec.get("prefer", ["svg", "pdf", "png", "jpg"])
        good = [i for i in infos if i["license"] and C.ext_of(i) in prefer
                and (i.get("width") or 0) >= int(spec.get("min_width", 600))]
        good.sort(key=lambda i: (prefer.index(C.ext_of(i)) if C.ext_of(i) in prefer else 9, -(i.get("width") or 0)))
        taken = 0
        for i in good:
            if taken >= int(spec.get("take", 5)):
                break
            if ctx.seen(i["page"], i["url"]):
                continue
            ext = C.ext_of(i)
            yield Candidate(
                title=C.clean_title(i["title"]), domain=spec["domain"], subtype=spec["subtype"],
                source_name="Wikimedia Commons", source_url=i["page"], license=i["license"],
                license_url=i["license_url"] or "", author=i["author"][:120], file_url=i["url"],
                preview_url=i["thumburl"] if ext not in ("svg", "png", "jpg", "gif") else None, format=ext,
                pattern=spec.get("pattern", "plan"), scale=spec.get("scale", "site"),
                applies_to=list(spec.get("applies_to", [])),
                notes=spec.get("note", f"Representative {spec['subtype'].replace('-', ' ')} from Commons category {cat}."),
                attribution_text=f'"{C.clean_title(i["title"])}" by {i["author"][:80] or "unknown"}, {i["license"]}, via Wikimedia Commons {i["page"]}',
            )
            taken += 1
