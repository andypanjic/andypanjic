"""Figure extraction from US-government PDFs (public domain): MUTCD 11th ed. Part 6 typical applications, FHWA STEP guide,
FAA AC 150/5360-12F airport signing. Pages are selected by caption regex and exported as single-page PDFs."""
import io, logging, re
from ..items import Candidate

SOURCE = "pdf_figures"
DOMAINS = ["construction", "design", "people"]
log = logging.getLogger("reflib.pdf_figures")
DOCS = [
    {"url": "https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part6.pdf", "name": "MUTCD 11th Edition Part 6", "author": "Federal Highway Administration",
     "domain": "construction", "subtype": "work-zone-layout", "pattern": "plan", "scale": "site", "applies": ["safety", "site planning", "circulation"],
     "caption": r"Figure 6P-(\d+)\.\s*([^\n]{5,90})", "take": 6, "note": "Current-edition typical application (2023), page exported from the official PDF."},
    {"url": "https://www.fhwa.dot.gov/innovation/everydaycounts/edc_5/docs/STEP-guide-improving-ped-safety.pdf", "name": "FHWA STEP guide", "author": "Federal Highway Administration",
     "domain": "people", "subtype": "pedestrian-flow", "pattern": "plan", "scale": "site", "applies": ["circulation", "safety"],
     "caption": r"Figure (\d+)\.\s*([^\n]{5,90})", "take": 4, "note": "Uncontrolled-crossing countermeasure figure."},
    {"url": "https://www.faa.gov/documentLibrary/media/Advisory_Circular/150_5360_12f.pdf", "name": "FAA AC 150/5360-12F", "author": "Federal Aviation Administration",
     "domain": "design", "subtype": "signage-wayfinding", "pattern": "schematic", "scale": "building", "applies": ["wayfinding"],
     "caption": r"Figure ([\d-]+)\.\s*([^\n]{5,90})", "take": 6, "note": "Airport terminal and roadway wayfinding figure from the FAA signing advisory circular."},
]


def collect(ctx):
    import fitz
    cfg = ctx.cfg.source(SOURCE)
    for d in cfg.get("docs") or DOCS:
        if ctx.remaining(d["domain"]) <= 0:
            continue
        try:
            pdf = ctx.http.get_bytes(d["url"])
        except Exception as e:  # noqa: BLE001
            log.warning("%s: %s", d["name"], e); continue
        doc = fitz.open(stream=pdf, filetype="pdf"); n = 0; seen = set()
        for i, page in enumerate(doc):
            if n >= int(d.get("take", 5)):
                break
            text = page.get_text()
            m = re.search(d["caption"], text)
            if not m or m.group(1) in seen or len(page.get_images()) + len(page.get_drawings()) < 5:
                continue
            seen.add(m.group(1))
            out = fitz.open(); out.insert_pdf(doc, from_page=i, to_page=i); b = io.BytesIO(); out.save(b)
            fig_title = re.sub(r"\s+", " ", m.group(2)).strip(" .")
            yield Candidate(title=f"{d['name']}, Figure {m.group(1)}: {fig_title}", domain=d["domain"], subtype=d["subtype"], source_name=d["name"], source_url=f"{d['url']}#page={i+1}",
                            license="Public Domain (US Government work)", author=d["author"], data=b.getvalue(), format="pdf", pattern=d["pattern"], scale=d["scale"],
                            applies_to=d["applies"], notes=d["note"], attribution_text=f"{d['name']}, Figure {m.group(1)}, {d['author']}, public domain, {d['url']} (page {i+1})")
            n += 1
