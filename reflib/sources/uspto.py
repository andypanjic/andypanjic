"""USPTO patent drawings (not subject to copyright absent a 37 CFR 1.71(d) notice, which we check on page 1).
Hand-picked patents from config; optional PatentsView search when PATENTSVIEW_API_KEY is set. Drawing pages are extracted as PDF."""
from __future__ import annotations
import io, logging
from ..items import Candidate

SOURCE = "uspto"
DOMAINS = ["qsr", "people"]
PDF = "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/{}"
PAGE = "https://ppubs.uspto.gov/pubwebapp/external.html?q={}.pn."
log = logging.getLogger("reflib.uspto")
DEFAULT = [  # number, title, subtype, pattern, applies, note
    ("7895797", "Drive-thru system with delayed-order parking and bypass lane", "drive-thru-layout", "plan", ["drive-thru", "queuing", "site planning"], "Site plan showing order point, pickup window, pull-forward bays and a bypass lane."),
    ("11776076", "Parallel queuing spaces feeding a drive-through lane", "queuing", "plan", ["drive-thru", "queuing"], "Multiple parallel queue positions merging into one pickup lane with status displays."),
    ("6940393", "Drive-thru order-ready signaling", "drive-thru-layout", "schematic", ["drive-thru"], "Lane schematic with signalling positions."),
    ("20040035643", "Drive-through capacity and queuing method", "queuing", "flow", ["drive-thru", "queuing"], "Flow and timing diagrams for drive-through service capacity."),
]


def _drawing_pages(pdf_bytes: bytes):
    """Return (figure_pdf_bytes, has_copyright_notice). Keeps pages whose text is mostly 'FIG.' labels."""
    import fitz
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    first = doc[0].get_text().lower()
    notice = "copyright" in first and ("1.71" in first or "portion of the disclosure" in first)
    keep = [i for i, p in enumerate(doc) if len(p.get_text().split()) < 120 and ("fig" in p.get_text().lower() or len(p.get_images()) > 0)]
    if not keep:
        return None, notice
    out = fitz.open()
    out.insert_pdf(doc, from_page=keep[0], to_page=keep[0])
    for i in keep[1:8]:
        out.insert_pdf(doc, from_page=i, to_page=i)
    b = io.BytesIO(); out.save(b); return b.getvalue(), notice


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for num, title, subtype, pattern, applies, note in [tuple(x) for x in cfg.get("patents", [])] or DEFAULT:
        domain = "qsr"
        if ctx.remaining(domain) <= 0:
            break
        try:
            pdf = ctx.http.get_bytes(PDF.format(num))
        except Exception as e:  # noqa: BLE001
            log.warning("patent %s: %s", num, e); continue
        figs, notice = _drawing_pages(pdf)
        if notice:
            log.info("skip %s: carries a copyright notice", num); continue
        if not figs:
            continue
        yield Candidate(title=f"US {num}: {title}", domain=domain, subtype=subtype, source_name="USPTO", source_url=PAGE.format(num),
                        license="Public Domain", license_url="https://www.uspto.gov/terms-use-uspto-websites", author=f"Patent applicant (US {num})",
                        file_url=None, data=figs, format="pdf", pattern=pattern, scale="site", applies_to=applies,
                        notes=note + " Drawing sheets extracted from the patent PDF.",
                        attribution_text=f"US patent {num} drawings, USPTO, not subject to copyright, {PDF.format(num)}")
