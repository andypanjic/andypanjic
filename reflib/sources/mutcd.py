"""FHWA MUTCD 2009 Chapter 6H typical applications: one GIF per figure plus the long-description page (US federal work)."""
from __future__ import annotations
import re

from ..items import Candidate

SOURCE = "mutcd"
DOMAINS = ["construction", "people"]
BASE = "https://mutcd.fhwa.dot.gov/htm/2009"
INDEX = f"{BASE}/part6/part6h.htm"


def _figure_titles(http) -> dict[int, str]:
    html = http.get_text(INDEX)
    titles = {}
    for m in re.finditer(r"Figure\s+6H-(\d+)\.?\s*(?:Typical Application\s+\d+\s*)?[—–-]?\s*([^<\n]{5,120})", html):
        n = int(m.group(1)); t = re.sub(r"\s+", " ", m.group(2)).strip(" .")
        titles.setdefault(n, t)
    return titles


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    titles = _figure_titles(ctx.http)
    figs = cfg.get("figures") or list(range(1, 47))
    notes = cfg.get("notes", {})
    for n in figs:
        if ctx.remaining("construction") <= 0:
            break
        url = f"{BASE}/images/fig6h_{n:02d}.gif"
        page = f"{BASE}/part6/fig6h_{n:02d}_longdesc.htm"
        t = titles.get(n, f"Typical Application {n}")
        yield Candidate(
            title=f"MUTCD TA-{n}: {t}", domain="construction", subtype="work-zone-layout", source_name="FHWA MUTCD 2009",
            source_url=page, license="Public Domain (US Government work)", author="Federal Highway Administration",
            file_url=url, format="gif", pattern="plan", scale="site",
            applies_to=["site planning", "safety", "circulation"],
            notes=notes.get(n, "Standard temporary traffic control layout; the reference vocabulary for work-zone drawings."),
            attribution_text=f"MUTCD 2009 Figure 6H-{n} (Typical Application {n}), Federal Highway Administration, public domain, {page}",
        )
