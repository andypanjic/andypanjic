"""Poly Haven models (CC0). Live API: credit "Powered by Poly Haven" in the gallery footer."""
from ..items import Candidate

SOURCE = "polyhaven"
DOMAINS = ["3d", "design"]
API = "https://api.polyhaven.com"
# categories relevant to interiors / site furniture; one or two per category
CATS = {"furniture": ("design", "interior", ["dining room", "site planning"]), "appliances": ("design", "interior", ["kitchen/BOH"]),
        "kitchen": ("design", "interior", ["kitchen/BOH"]), "street": ("3d", "mesh", ["site planning", "wayfinding"]),
        "industrial": ("3d", "mesh", ["reality capture"]), "props": ("3d", "mesh", ["reality capture"]),
        "building": ("3d", "mesh", ["architecture"]), "lighting": ("design", "interior", ["dining room"])}


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE); per_cat = int(cfg.get("per_category", 2)); res = cfg.get("resolution", "1k")
    assets = ctx.http.get_json(f"{API}/assets", {"t": "models"})
    for cat, spec in (cfg.get("categories") or CATS).items():
        domain, subtype, applies = spec[0], spec[1], list(spec[2])
        picks = sorted([(k, v) for k, v in assets.items() if cat in v.get("categories", [])], key=lambda kv: -kv[1].get("download_count", 0))[:per_cat]
        for aid, meta in picks:
            if ctx.remaining(domain) <= 0:
                break
            files = ctx.http.get_json(f"{API}/files/{aid}")
            g = files.get("gltf", {}).get(res) or next(iter(files.get("gltf", {}).values()), None)
            if not g:
                continue
            glb = g.get("gltf", {})
            authors = ", ".join(meta.get("authors", {}).keys())
            yield Candidate(
                title=meta.get("name", aid), domain=domain, subtype=subtype, source_name="Poly Haven", source_url=f"https://polyhaven.com/a/{aid}",
                license="CC0-1.0", author=authors or "Poly Haven", file_url=glb.get("url"), format="gltf",
                preview_url=f"https://cdn.polyhaven.com/asset_img/primary/{aid}.png?width=512", pattern="mesh", scale="object",
                applies_to=applies, notes=f"Scanned/modelled {cat} asset; tags: {', '.join(meta.get('tags', [])[:6])}.",
                attribution_text=f"{meta.get('name', aid)} by {authors or 'Poly Haven'}, CC0, https://polyhaven.com/a/{aid}",
                link_only=True,  # glTF bundles reference external textures; keep the page link + preview and the .gltf descriptor
            )
