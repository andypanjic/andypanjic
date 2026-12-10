"""Vadere pedestrian simulator scenarios (LGPL-3.0): JSON with obstacles/sources/targets -> we render SVG layout diagrams."""
import json, logging
from ..items import Candidate

SOURCE = "vadere"
DOMAINS = ["people"]
RAW = "https://gitlab.lrz.de/vadere/vadere/-/raw/master/"
PAGE = "https://gitlab.lrz.de/vadere/vadere/-/blob/master/"
log = logging.getLogger("reflib.vadere")
DEFAULT = [("Scenarios/Demos/bus_station/scenarios/bus_station.scenario", "queue-layout", "Bus station platform with queuing sources and targets."),
           ("Scenarios/Demos/supermarket/scenarios/Liddle_osm_v4.scenario", "circulation-diagram", "Supermarket layout from OSM with shelves as obstacles; retail circulation."),
           ("Scenarios/Demos/IntersectingPedStream/scenarios/IntersectingPedStream.scenario", "pedestrian-flow", "Two crossing pedestrian streams."),
           ("Scenarios/Demos/SocialDistancing/scenarios/queue.scenario", "queue-layout", "Queue geometry with distancing."),
           ("Scenarios/Demos/HM_stairs/scenarios/HM_stairs.scenario", "circulation-diagram", "Stair and corridor evacuation geometry.")]


def _svg(scn: dict) -> bytes:
    topo = scn.get("scenario", {}).get("topography", {})
    attrs = topo.get("attributes", {}); b = attrs.get("bounds", {"x": 0, "y": 0, "width": 50, "height": 50})
    W, H = b["width"], b["height"]
    def poly(shape, fill, stroke):
        if shape.get("type") == "RECTANGLE":
            return f'<rect x="{shape["x"]}" y="{H - shape["y"] - shape["height"]}" width="{shape["width"]}" height="{shape["height"]}" fill="{fill}" stroke="{stroke}" stroke-width="0.15"/>'
        if shape.get("type") == "POLYGON":
            pts = " ".join(f'{p["x"]},{H - p["y"]}' for p in shape.get("points", []))
            return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="0.15"/>'
        return ""
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b["x"] - 1} -1 {W + 2} {H + 2}" width="800" height="{800 * (H + 2) / (W + 2):.0f}"><rect x="{b["x"]}" y="0" width="{W}" height="{H}" fill="#fafafa" stroke="#999" stroke-width="0.2"/>']
    parts += [poly(o["shape"], "#5a5a5a", "#333") for o in topo.get("obstacles", [])]
    parts += [poly(s["shape"], "#7fb069", "#3a7d34") for s in topo.get("sources", [])]
    parts += [poly(t["shape"], "#e07a5f", "#b5402a") for t in topo.get("targets", [])]
    parts += [poly(s["shape"], "#f2cc8f", "#c99a3c") for s in topo.get("stairs", [])]
    parts.append("</svg>")
    return "".join(parts).encode()


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for rel, subtype, note in [tuple(x) for x in cfg.get("scenarios", [])] or DEFAULT:
        if ctx.remaining("people") <= 0:
            break
        try:
            raw = ctx.http.get_bytes(RAW + rel); scn = json.loads(raw)
        except Exception as e:  # noqa: BLE001
            log.warning("%s: %s", rel, e); continue
        name = scn.get("name") or rel.split("/")[-1].replace(".scenario", "")
        yield Candidate(title=f"Vadere scenario: {name}", domain="people", subtype=subtype, source_name="Vadere", source_url=PAGE + rel, license="LGPL-3.0",
                        author="Vadere team, Munich University of Applied Sciences", file_url=None, data=_svg(scn), format="svg", pattern="plan", scale="building",
                        applies_to=["circulation", "queuing"], notes=note + " SVG rendered by reflib from the scenario JSON (grey obstacles, green sources, red targets).",
                        attribution_text=f"Vadere scenario {name}, LGPL-3.0, {PAGE + rel}; diagram rendered by reflib", extra={"scenario_json": raw})
