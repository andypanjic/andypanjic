"""deck.gl website examples (MIT): ready demo thumbnails + the small sample datasets they visualise."""
from ..items import Candidate
from ._repo import Repo

SOURCE = "deckgl"
DOMAINS = ["maps"]
REPO = "visgl/deck.gl-data"
PICKS = {  # layer thumb stem -> (title, subtype, pattern, note, data file or None)
    "arc": ("Arc layer: county-to-county flows", "thematic-map", "network", "Origin-destination arcs; the canonical flow map.", "website/counties.json"),
    "hexagon": ("Hexagon layer: UK road accidents", "thematic-map", "heatmap", "Aggregated 3D hex bins; density heatmap on a basemap.", None),
    "heatmap": ("Heatmap layer", "thematic-map", "heatmap", "Continuous density surface over points.", None),
    "scatterplot": ("Scatterplot layer: BART stations", "thematic-map", "map", "Point symbol sizing on a dark basemap.", "website/bart-stations.json"),
    "geojson": ("GeoJSON layer: Vancouver blocks", "thematic-map", "map", "Choropleth extrusion by attribute.", None),
    "trips": ("Trips layer: animated taxi routes", "thematic-map", "flow", "Movement traces over time; people/vehicle movement visual.", None),
    "path": ("Path layer: BART lines", "site-map", "network", "Transit network linework.", "website/bart-lines.json"),
    "screen-grid": ("Screen-grid layer", "thematic-map", "heatmap", "Screen-space grid aggregation.", None),
    "contour": ("Contour layer", "thematic-map", "heatmap", "Iso-lines/bands from point density.", None),
    "icon": ("Icon layer: meteorites", "thematic-map", "map", "Clustered icon placement.", None),
}


def collect(ctx):
    repo = Repo(ctx, REPO)
    for stem, (title, subtype, pattern, note, data_rel) in PICKS.items():
        if ctx.remaining("maps") <= 0:
            break
        thumb = f"images/layers/demo-thumb-{stem}.jpg"
        if not repo.exists(thumb):
            continue
        rel = data_rel if data_rel and repo.exists(data_rel) else thumb
        c = repo.candidate(rel, title=f"deck.gl: {title}", domain="maps", subtype=subtype, license="MIT", author="vis.gl / OpenJS Foundation", pattern=pattern,
                           scale="region", applies_to=["portfolio", "basemap", "circulation"], notes=note, source_name="deck.gl examples",
                           preview_rel=thumb, fmt="geojson" if rel.endswith(".json") and rel != thumb else None)
        c.source_url = f"https://deck.gl/examples/{stem}-layer"
        yield c
