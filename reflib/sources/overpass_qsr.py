"""OSM fast-food + drive-through footprints via Overpass (ODbL). One-off, cached queries per bbox; rendered to GeoJSON + a schematic SVG site plan.
Attribution: © OpenStreetMap contributors, ODbL. If Overpass is unreachable the source logs and yields nothing."""
import json, logging
from ..items import Candidate
from . import _overpass as OP

SOURCE = "overpass_qsr"
DOMAINS = ["qsr", "maps"]
log = logging.getLogger("reflib.overpass")
DEFAULT = [("41.88,-87.70,41.92,-87.62", "Chicago west side"), ("33.74,-84.44,33.80,-84.36", "Atlanta"), ("30.25,-97.78,30.30,-97.70", "Austin")]
QL = """[out:json][timeout:40];
(
  nwr["amenity"="fast_food"]["drive_through"="yes"]({bbox});
);
out body geom;
(
  way["building"](around:25)->.b;
  way["highway"="service"](around:60);
);
out body geom;"""


def _svg(gj: dict) -> bytes:
    pts = [c for f in gj["features"] for c in _coords(f["geometry"])]
    if not pts:
        raise ValueError("empty")
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    W = (x1 - x0) or 1e-4; H = (y1 - y0) or 1e-4; k = 800 / W
    def P(c): return f"{(c[0]-x0)*k:.1f},{(y1-c[1])*k:.1f}"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{H*k:.0f}" viewBox="0 0 800 {H*k:.0f}"><rect width="100%" height="100%" fill="#fff"/>']
    for f in gj["features"]:
        g, p = f["geometry"], f["properties"]
        if g["type"] == "Polygon":
            fill = "#e07a5f" if p.get("amenity") == "fast_food" else "#cfd6de"
            out.append(f'<polygon points="{" ".join(P(c) for c in g["coordinates"][0])}" fill="{fill}" stroke="#333" stroke-width="0.8"/>')
        elif g["type"] == "LineString":
            out.append(f'<polyline points="{" ".join(P(c) for c in g["coordinates"])}" fill="none" stroke="#6b7280" stroke-width="2" stroke-dasharray="4 3"/>')
        elif g["type"] == "Point":
            out.append(f'<circle cx="{P(g["coordinates"]).split(",")[0]}" cy="{P(g["coordinates"]).split(",")[1]}" r="5" fill="#e07a5f"/>')
    out.append('<text x="10" y="20" font-family="sans-serif" font-size="12" fill="#333">© OpenStreetMap contributors (ODbL) · red = fast food with drive-through, dashed = service roads</text></svg>')
    return "".join(out).encode()


def _coords(g):
    t = g["type"]
    if t == "Point": return [g["coordinates"]]
    if t == "LineString": return g["coordinates"]
    if t == "Polygon": return g["coordinates"][0]
    if t == "MultiPolygon": return [c for poly in g["coordinates"] for c in poly[0]]
    return []


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for bbox, label in [tuple(x) for x in cfg.get("bboxes", [])] or DEFAULT:
        if ctx.remaining("qsr") <= 0:
            break
        try:
            osm = OP.query(ctx.http, QL.format(bbox=bbox))
        except Exception as e:  # noqa: BLE001
            log.warning("Overpass unreachable or refused for %s: %s", label, e); continue
        gj = OP.to_geojson(osm)
        n_dt = sum(1 for f in gj["features"] if f["properties"].get("drive_through") == "yes")
        if n_dt == 0:
            continue
        url = f"https://www.openstreetmap.org/#map=15/{(float(bbox.split(',')[0])+float(bbox.split(',')[2]))/2:.4f}/{(float(bbox.split(',')[1])+float(bbox.split(',')[3]))/2:.4f}"
        common = dict(domain="qsr", subtype="site-footprint", source_name="OpenStreetMap (Overpass)", license="ODbL-1.0", author="OpenStreetMap contributors", scale="district",
                      applies_to=["drive-thru", "site planning"], attribution_text=f"Map data © OpenStreetMap contributors, ODbL 1.0, {url}")
        yield Candidate(title=f"Fast-food drive-throughs, {label} (GeoJSON)", source_url=url, data=json.dumps(gj).encode(), format="geojson", pattern="map",
                        notes=f"{n_dt} fast-food POIs tagged drive_through=yes with nearby building footprints and service roads; raw data for site-plan studies.", **common)
        try:
            yield Candidate(title=f"Fast-food drive-throughs, {label} (schematic)", source_url=url + "#svg", data=_svg(gj), format="svg", pattern="plan",
                            notes="Schematic rendered by reflib from the same OSM extract: footprints plus service-road loops around each drive-through.", **common)
        except Exception as e:  # noqa: BLE001
            log.warning("svg %s: %s", label, e)
