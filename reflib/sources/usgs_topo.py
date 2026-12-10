"""USGS National Map: US Topo and historical topo maps via TNM Access. GeoPDFs are 30-40 MB -> we keep the USGS preview thumbnail,
metadata and link (link_only), which is what a basemap-style reference needs."""
from ..items import Candidate

SOURCE = "usgs_topo"
DOMAINS = ["maps"]
TNM = "https://tnmaccess.nationalmap.gov/api/v1/products"
DEFAULT = [("US Topo Current", "-122.52,37.70,-122.35,37.83", "San Francisco"), ("Historical Topographic Maps", "-122.52,37.70,-122.35,37.83", "San Francisco"),
           ("US Topo Current", "-105.02,39.72,-104.97,39.77", "Denver"), ("Historical Topographic Maps", "-74.03,40.70,-73.97,40.76", "Manhattan")]


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE); per = int(cfg.get("per_query", 2))
    for ds, bbox, label in [tuple(q) for q in cfg.get("queries", [])] or DEFAULT:
        if ctx.remaining("maps") <= 0:
            break
        r = ctx.http.get_json(TNM, {"datasets": ds, "bbox": bbox, "max": 12, "outputFormat": "JSON"})
        items = sorted(r.get("items", []), key=lambda i: i.get("publicationDate", ""), reverse=(ds != "Historical Topographic Maps"))
        n = 0
        for it in items:
            if n >= per or not it.get("previewGraphicURL"):
                continue
            yield Candidate(
                title=f"{it['title']}", domain="maps", subtype="basemap-style", source_name="USGS National Map", source_url=it.get("metaUrl") or it["downloadURL"],
                license="Public Domain (US Government work)", author="U.S. Geological Survey", file_url=it["downloadURL"], preview_url=it["previewGraphicURL"],
                format="pdf", pattern="map", scale="district", applies_to=["basemap", "site planning"], link_only=True,
                notes=f"{ds} sheet near {label} ({it.get('sizeInBytes', 0)/2**20:.0f} MB GeoPDF, linked); classic topographic symbolisation.",
            )
            n += 1
