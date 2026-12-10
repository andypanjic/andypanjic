"""JuPedSim example geometries (LGPL-3.0): WKT polygons rendered to SVG; Menge scenario XMLs (Apache-2.0) likewise."""
import logging, re
from ..items import Candidate
from ._repo import Repo

SOURCE = "jupedsim"
DOMAINS = ["people"]
log = logging.getLogger("reflib.jupedsim")
JPS = {"examples/geometry/arena.wkt": "Arena with concentric walkways and exits.", "examples/geometry/double_bottleneck.wkt": "Two successive bottlenecks; the classic flow-capacity geometry.",
       "examples/geometry/SiB2023_entrance.wkt": "Event entrance with queue barriers.", "examples/geometry/corner_with_shortcut.wkt": "Corridor corner with shortcut; route-choice study geometry."}
MENGE = {"examples/core/tradeshow/tradeshowS.xml": "Trade-show hall with booths; crowd simulation layout.", "examples/core/stadium/stadiumS.xml": "Stadium egress geometry.",
         "examples/core/office/officeS.xml": "Office floor with rooms and corridors."}


def _wkt_svg(txt: str) -> bytes:
    polys = re.findall(r"\(\(([^()]+)\)\)", txt)
    pts = [[tuple(map(float, p.split()[:2])) for p in ring.split(",")] for ring in polys]
    allp = [p for r in pts for p in r]
    if not allp:
        raise ValueError("no polygons")
    xs, ys = [p[0] for p in allp], [p[1] for p in allp]; x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys); W, H = x1 - x0, y1 - y0
    body = "".join(f'<polygon points="{" ".join(f"{x - x0},{y1 - y}" for x, y in r)}" fill="#eef2f7" stroke="#1d2230" stroke-width="{max(W, H) / 400}"/>' for r in pts)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-W*0.02} {-H*0.02} {W*1.04} {H*1.04}" width="800" height="{800*H/W:.0f}">{body}</svg>'.encode()


def _menge_svg(xml: str) -> bytes:
    segs = re.findall(r'<Obstacle[^>]*>(.*?)</Obstacle>', xml, re.S)
    rings = [[tuple(map(float, m)) for m in re.findall(r'<Vertex p_x="([-\d.]+)" p_y="([-\d.]+)"', s)] for s in segs]
    rings = [r for r in rings if len(r) >= 2]
    if not rings:
        raise ValueError("no obstacles")
    allp = [p for r in rings for p in r]; xs, ys = [p[0] for p in allp], [p[1] for p in allp]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys); W, H = (x1 - x0) or 1, (y1 - y0) or 1
    body = "".join(f'<polyline points="{" ".join(f"{x - x0},{y1 - y}" for x, y in r)}" fill="#dde3ea" fill-opacity="0.6" stroke="#1d2230" stroke-width="{max(W, H) / 400}"/>' for r in rings)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-W*0.02} {-H*0.02} {W*1.04} {H*1.04}" width="800" height="{800*H/W:.0f}">{body}</svg>'.encode()


def collect(ctx):
    j = Repo(ctx, "PedestrianDynamics/jupedsim")
    for rel, note in JPS.items():
        if ctx.remaining("people") <= 0 or not j.exists(rel):
            continue
        try:
            svg = _wkt_svg(j.read(rel).decode())
        except Exception as e:  # noqa: BLE001
            log.warning("%s: %s", rel, e); continue
        c = j.candidate(rel, title=f"JuPedSim geometry: {rel.split('/')[-1][:-4].replace('_', ' ')}", domain="people", subtype="circulation-diagram", license="LGPL-3.0",
                        author="JuPedSim (Forschungszentrum Jülich)", pattern="plan", scale="building", applies_to=["circulation", "queuing"],
                        notes=note + " Rendered to SVG by reflib from the WKT.", source_name="JuPedSim", fmt="svg", data=svg)
        yield c
    m = Repo(ctx, "MengeCrowdSim/Menge")
    for rel, note in MENGE.items():
        if ctx.remaining("people") <= 0 or not m.exists(rel):
            continue
        try:
            svg = _menge_svg(m.read(rel).decode("utf-8", "replace"))
        except Exception as e:  # noqa: BLE001
            log.warning("%s: %s", rel, e); continue
        yield m.candidate(rel, title=f"Menge scenario: {rel.split('/')[-2]}", domain="people", subtype="crowd-simulation", license="Apache-2.0", author="Menge (UNC Chapel Hill)",
                          pattern="plan", scale="building", applies_to=["circulation"], notes=note + " Obstacle geometry rendered to SVG by reflib.", source_name="Menge", fmt="svg", data=svg)
