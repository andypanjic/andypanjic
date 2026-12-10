"""Basemap style JSONs (OpenMapTiles Bright/Positron CC BY 4.0 design, CARTO BSD-3, Protomaps CC0, MapLibre demotiles BSD-3) with a
thumbnail rendered in headless MapLibre against keyless OpenFreeMap tiles (reflib/render/render_map.mjs)."""
import logging, subprocess, json
from pathlib import Path
from ..items import Candidate

SOURCE = "map_styles"
DOMAINS = ["maps"]
log = logging.getLogger("reflib.map_styles")
STYLES = [
    ("OpenMapTiles OSM Bright", "https://raw.githubusercontent.com/openmaptiles/osm-bright-gl-style/master/style.json", "https://github.com/openmaptiles/osm-bright-gl-style", "CC-BY-4.0", "OpenMapTiles contributors", "General-purpose bright basemap; the de-facto open reference style."),
    ("OpenMapTiles Positron", "https://raw.githubusercontent.com/openmaptiles/positron-gl-style/master/style.json", "https://github.com/openmaptiles/positron-gl-style", "CC-BY-4.0", "OpenMapTiles / CARTO", "Light grey basemap for thematic overlays."),
    ("OpenFreeMap Liberty", "https://raw.githubusercontent.com/hyperknot/openfreemap-styles/main/styles/liberty/style.json", "https://github.com/hyperknot/openfreemap-styles", "CC-BY-4.0", "OpenFreeMap (Zsolt Ero) / Maputnik", "Balanced colour basemap, keyless tiles."),
    ("CARTO Dark Matter", "https://raw.githubusercontent.com/CartoDB/basemap-styles/master/mapboxgl/dark-matter.json", "https://github.com/CartoDB/basemap-styles", "BSD-3-Clause", "CARTO", "Dark basemap for dashboards and data overlays."),
    ("CARTO Voyager", "https://raw.githubusercontent.com/CartoDB/basemap-styles/master/mapboxgl/voyager.json", "https://github.com/CartoDB/basemap-styles", "BSD-3-Clause", "CARTO", "Warm, label-rich basemap."),
    ("MapLibre demotiles", "https://demotiles.maplibre.org/style.json", "https://github.com/maplibre/demotiles", "BSD-3-Clause", "MapLibre contributors", "Minimal country-level style; shows the bare style-spec structure."),
]
OFM = "https://tiles.openfreemap.org/planet"


def collect(ctx):
    script = Path(__file__).resolve().parent.parent / "render" / "render_map.mjs"
    for name, url, page, lic, author, note in STYLES:
        if ctx.remaining("maps") <= 0:
            break
        try:
            style = ctx.http.get_json(url)
        except Exception as e:  # noqa: BLE001
            log.warning("%s: %s", name, e); continue
        preview = None
        tmp = ctx.cfg.cache_dir / "maprender"; tmp.mkdir(parents=True, exist_ok=True)
        sp = tmp / (name.replace(" ", "_") + ".json"); out = tmp / (name.replace(" ", "_") + ".png")
        # point OpenMapTiles-schema sources at OpenFreeMap so the render needs no key; leave demotiles alone
        s2 = json.loads(json.dumps(style))
        if "demotiles" not in url:
            for sid, src in s2.get("sources", {}).items():
                if src.get("type") == "vector":
                    src.pop("tiles", None); src["url"] = OFM
            s2.pop("sprite", None) if "carto" in url.lower() else None
        sp.write_text(json.dumps(s2))
        r = subprocess.run(["node", str(script), str(sp), str(out)], capture_output=True, text=True, timeout=240)
        if r.returncode == 0 and out.exists():
            preview = out.read_bytes()
        else:
            log.warning("map render failed for %s: %s", name, r.stderr[-300:])
        c = Candidate(title=f"Basemap style: {name}", domain="maps", subtype="basemap-style", source_name="MapLibre style JSON", source_url=page, license=lic, author=author,
                      file_url=url, format="json", pattern="map", scale="district", applies_to=["basemap"], notes=note + " Thumbnail rendered headlessly over OpenFreeMap tiles (© OpenStreetMap contributors).",
                      attribution_text=f"{name} style by {author}, {lic}, {page}; tiles © OpenStreetMap contributors (ODbL) via OpenFreeMap")
        if preview:
            c.extra["preview_bytes"] = preview
            c.preview_url = "data:preview"  # handled in pipeline via extra
        yield c
