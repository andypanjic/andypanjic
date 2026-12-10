"""Overpass API helper. Policy: https://dev.overpass-api.de/overpass-doc/en/preface/commons.html
(descriptive UA, light queries, back off on 429/504). All results are ODbL: © OpenStreetMap contributors."""
from __future__ import annotations
import time

ENDPOINT = "https://overpass-api.de/api/interpreter"


def query(http, ql: str, retries: int = 3) -> dict:
    for i in range(retries):
        try:
            return http.get_json(ENDPOINT, {"data": ql})
        except Exception as e:  # noqa: BLE001
            if i == retries - 1:
                raise
            time.sleep(10 * (i + 1))
    raise RuntimeError("unreachable")


def to_geojson(osm: dict) -> dict:
    """Minimal OSM-JSON (out geom) -> GeoJSON FeatureCollection (ways as polygons/lines, nodes as points)."""
    feats = []
    for el in osm.get("elements", []):
        props = {"id": f"{el['type']}/{el['id']}", **el.get("tags", {})}
        if el["type"] == "node":
            geom = {"type": "Point", "coordinates": [el["lon"], el["lat"]]}
        elif el["type"] == "way" and el.get("geometry"):
            coords = [[p["lon"], p["lat"]] for p in el["geometry"]]
            closed = coords[0] == coords[-1] and len(coords) > 3
            geom = {"type": "Polygon", "coordinates": [coords]} if closed and "building" in props or props.get("area") == "yes" else {"type": "LineString", "coordinates": coords}
        elif el["type"] == "relation" and el.get("members"):
            rings = [[[p["lon"], p["lat"]] for p in m["geometry"]] for m in el["members"] if m.get("geometry") and m.get("role") in ("outer", "")]
            if not rings:
                continue
            geom = {"type": "MultiPolygon", "coordinates": [[r] for r in rings if r[0] == r[-1]]}
        else:
            continue
        feats.append({"type": "Feature", "properties": props, "geometry": geom})
    return {"type": "FeatureCollection", "features": feats,
            "attribution": "© OpenStreetMap contributors, ODbL 1.0 — https://www.openstreetmap.org/copyright"}
