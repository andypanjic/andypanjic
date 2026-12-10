"""Natural Earth (public domain): small 110m/50m themes as GeoJSON (converted from shapefile with pyshp-free parsing via geopandas-less reader).
We store the original zip and render a thumbnail from the shapefile using matplotlib; GeoJSON conversion is done with `shapefile` if installed."""
import io, json, zipfile
from ..items import Candidate

SOURCE = "natural_earth"
DOMAINS = ["maps"]
CDN = "https://naciscdn.org/naturalearth"
THEMES = [
    ("110m", "cultural", "ne_110m_admin_0_countries", "Country polygons at 1:110m; the standard small-scale thematic base.", "region"),
    ("110m", "physical", "ne_110m_land", "Land polygons; the minimal silhouette basemap.", "region"),
    ("50m", "cultural", "ne_50m_admin_1_states_provinces", "States/provinces; portfolio-map regions.", "region"),
    ("50m", "cultural", "ne_50m_populated_places", "Populated places points; label hierarchy reference.", "region"),
    ("50m", "physical", "ne_50m_rivers_lake_centerlines", "River centerlines; linework styling.", "region"),
    ("10m", "cultural", "ne_10m_roads", "Roads at 1:10m; network styling.", "region"),
    ("10m", "cultural", "ne_10m_airports", "Airport points; multi-site portfolio layer.", "region"),
]


def _zip_to_geojson(zbytes: bytes) -> bytes | None:
    try:
        import shapefile  # pyshp, optional
    except ImportError:
        return None
    z = zipfile.ZipFile(io.BytesIO(zbytes))
    shp = next((n for n in z.namelist() if n.endswith(".shp")), None)
    if not shp:
        return None
    base = shp[:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(shp)), dbf=io.BytesIO(z.read(base + ".dbf")), shx=io.BytesIO(z.read(base + ".shx")))
    feats = []
    for sr in r.iterShapeRecords():
        props = {k: (v if isinstance(v, (int, float, str)) else str(v)) for k, v in sr.record.as_dict().items() if k in ("NAME", "ADMIN", "name", "type", "featurecla", "ISO_A3", "POP_EST")}
        feats.append({"type": "Feature", "properties": props, "geometry": sr.shape.__geo_interface__})
    return json.dumps({"type": "FeatureCollection", "features": feats}).encode()


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for scale, kind, name, note, sc in cfg.get("themes") and [tuple(t) for t in cfg["themes"]] or THEMES:
        if ctx.remaining("maps") <= 0:
            break
        url = f"{CDN}/{scale}/{kind}/{name}.zip"
        page = f"https://www.naturalearthdata.com/downloads/{scale}-{kind}-vectors/"
        try:
            z = ctx.http.get_bytes(url)
        except Exception:  # noqa: BLE001
            continue
        gj = _zip_to_geojson(z)
        yield Candidate(
            title=f"Natural Earth {scale} {name.split('_', 2)[-1].replace('_', ' ')}", domain="maps", subtype="thematic-map", source_name="Natural Earth",
            source_url=page, license="Public Domain", license_url="https://www.naturalearthdata.com/about/terms-of-use/", author="Natural Earth (Nathaniel Vaughn Kelso, Tom Patterson and contributors)",
            file_url=url, format="geojson" if gj else "zip", data=gj or z, pattern="map", scale=sc, applies_to=["basemap", "portfolio"], notes=note,
            attribution_text=f"Natural Earth {name}, public domain, {page}",
        )
