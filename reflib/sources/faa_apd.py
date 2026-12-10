"""FAA airport diagrams (d-TPP, US Government work): drawn site plans of airfields, one PDF each (~300 KB)."""
import re
from ..items import Candidate

SOURCE = "faa_apd"
DOMAINS = ["maps", "construction"]
BASE = "https://aeronav.faa.gov/d-tpp"
# airport identifiers (metafile apt_ident) we want: a spread of hub, regional and GA fields
PICKS = ["ATL", "ORD", "DEN", "SFO", "DFW", "SEA", "BOS", "PDX", "AUS", "BNA", "SAN", "MDW", "BUR", "APA", "HPN", "TEB"]


def _cycle(http) -> str:
    html = http.get_text(f"{BASE}/")
    cycles = sorted(set(re.findall(r'href="(\d{4})/"', html)))
    return cycles[-1] if cycles else "2612"


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    cyc = cfg.get("cycle") or _cycle(ctx.http)
    meta = ctx.http.get_text(f"{BASE}/{cyc}/xml_data/d-tpp_Metafile.xml")
    picks = cfg.get("airports") or PICKS
    # parse <airport_name ... apt_ident="ATL" ...> <record> ... <chart_code>APD</chart_code> <chart_name>AIRPORT DIAGRAM</chart_name> <pdf_name>00026AD.PDF</pdf_name>
    for m in re.finditer(r'<airport_name[^>]*apt_ident="([A-Z0-9]+)"[^>]*>(.*?)</airport_name>', meta, re.S):
        ident, body = m.group(1), m.group(2)
        if ident not in picks or ctx.remaining("maps") <= 0:
            continue
        name = re.search(r'ID="[^"]*"[^>]*>', m.group(0))
        apt_name = re.search(r'military="[^"]*"\s+apt_ident="[^"]*"\s+icao_ident="[^"]*"\s+alnum="[^"]*"\s+ID="([^"]*)"', m.group(0))
        rec = re.search(r"<record>(?:(?!</record>).)*?<chart_code>APD</chart_code>(?:(?!</record>).)*?<pdf_name>([^<]+)</pdf_name>", body, re.S)
        if not rec:
            continue
        pdf = rec.group(1)
        full = re.search(r'>\s*<airport_name[^>]*ID="([^"]+)"', m.group(0))
        title_name = (apt_name or full).group(1) if (apt_name or full) else ident
        yield Candidate(
            title=f"Airport diagram {ident}: {title_name.title()}", domain="maps", subtype="site-map", source_name="FAA d-TPP",
            source_url=f"{BASE}/{cyc}/{pdf}", license="Public Domain (US Government work)", author="Federal Aviation Administration",
            file_url=f"{BASE}/{cyc}/{pdf}", format="pdf", pattern="plan", scale="site", applies_to=["site planning", "circulation", "wayfinding"],
            notes="Official airfield diagram: a disciplined, monochrome site plan with runways, taxiways, aprons and hold lines.",
            attribution_text=f"FAA Airport Diagram {ident}, d-TPP cycle {cyc}, public domain, {BASE}/{cyc}/{pdf}",
        )
