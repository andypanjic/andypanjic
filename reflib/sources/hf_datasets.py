"""Hugging Face Hub datasets with open license tags. We fetch a few preview rows per dataset through datasets-server
(signed URLs expire within hours, so the image is downloaded immediately) and draw the annotation overlay ourselves.
Gated datasets are skipped. HF_TOKEN is optional (rate limits only)."""
from __future__ import annotations
import io, json, logging
from ..items import Candidate

SOURCE = "hf_datasets"
DOMAINS = ["cv", "aec"]
API = "https://huggingface.co/api/datasets"
ROWS = "https://datasets-server.huggingface.co/rows"
SPLITS = "https://datasets-server.huggingface.co/splits"
LIC = {"cc-by-4.0": "CC-BY-4.0", "cc-by-sa-4.0": "CC-BY-SA-4.0", "cc0-1.0": "CC0-1.0", "mit": "MIT", "apache-2.0": "Apache-2.0", "cc-by-3.0": "CC-BY-3.0", "cc-by-2.0": "CC-BY-2.0"}
log = logging.getLogger("reflib.hf")
DEFAULT = [  # dataset, domain, subtype, applies, note
    ("Voxel51/dacl10k", "cv", "segmentation-overlay", ["deviation detection", "annotation"], "Bridge-damage semantic segmentation; polygon masks on infrastructure photos."),
    ("keremberke/satellite-building-segmentation", "cv", "segmentation-overlay", ["site planning", "annotation"], "Building footprints segmented on aerial imagery."),
    ("LibreYOLO/construction-safety-gsnvb", "cv", "detection-overlay", ["safety", "annotation"], "PPE / construction-site detection boxes."),
    ("Voxel51/FloorPlanCAD", "aec", "plan", ["architecture", "annotation"], "CAD floor plans with symbol-level annotations."),
    ("zimhe/manual-floor-plan-1k", "aec", "plan", ["architecture"], "Hand-made floor plan raster set (MIT)."),
]


def _headers(ctx):
    tok = ctx.cfg.key("HF_TOKEN")
    return {"Authorization": f"Bearer {tok}"} if tok else None


def _draw_overlay(img_bytes: bytes, objs) -> bytes:
    from PIL import Image, ImageDraw
    im = Image.open(io.BytesIO(img_bytes)).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    pal = [(230, 57, 70), (29, 53, 87), (69, 123, 157), (247, 127, 0), (42, 157, 143), (155, 93, 229)]
    for i, o in enumerate(objs or []):
        col = pal[i % len(pal)]
        if "bbox" in o and o["bbox"]:
            x, y, w, h = o["bbox"][:4]
            if w < 1.5 and h < 1.5: x, y, w, h = x * im.width, y * im.height, w * im.width, h * im.height
            d.rectangle([x, y, x + w, y + h], outline=col + (255,), width=3)
        for poly in (o.get("segmentation") or []):
            if isinstance(poly, list) and len(poly) >= 6:
                pts = list(zip(poly[0::2], poly[1::2])); d.polygon(pts, fill=col + (70,), outline=col + (255,))
    out = io.BytesIO(); im.save(out, "JPEG", quality=88); return out.getvalue()


def _objects(row: dict):
    for k in ("objects", "annotations", "labels"):
        v = row.get(k)
        if isinstance(v, dict) and ("bbox" in v or "segmentation" in v):
            n = len(v.get("bbox") or v.get("segmentation") or [])
            return [{"bbox": (v.get("bbox") or [None] * n)[i], "segmentation": [(v.get("segmentation") or [None] * n)[i]] if v.get("segmentation") else []} for i in range(n)]
        if isinstance(v, list):
            return v
    return []


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE); per = int(cfg.get("rows_per_dataset", 3)); hdr = _headers(ctx)
    for ds, domain, subtype, applies, note in [tuple(x) for x in cfg.get("datasets", [])] or DEFAULT:
        if ctx.remaining(domain) <= 0:
            continue
        try:
            meta = ctx.http.get_json(f"{API}/{ds}", headers=hdr)
        except Exception as e:  # noqa: BLE001
            log.warning("%s: %s", ds, e); continue
        if meta.get("gated"):
            log.info("skip gated %s", ds); continue
        tag = next((t.split(":", 1)[1] for t in meta.get("tags", []) if t.startswith("license:")), (meta.get("cardData") or {}).get("license"))
        tag = tag[0] if isinstance(tag, list) else tag
        lic = LIC.get((tag or "").lower())
        if not lic:
            log.info("skip %s: license %r", ds, tag); continue
        try:
            sp = ctx.http.get_json(SPLITS, {"dataset": ds}, headers=hdr)["splits"][0]
            rows = ctx.http.get_json(ROWS, {"dataset": ds, "config": sp["config"], "split": sp["split"], "offset": 0, "length": per}, headers=hdr, force=True)
        except Exception as e:  # noqa: BLE001
            log.warning("rows %s: %s", ds, e); continue
        for r in rows.get("rows", []):
            row = r["row"]; img = next((v for v in row.values() if isinstance(v, dict) and v.get("src") and "image" in str(v.get("src", "")).lower() or isinstance(v, dict) and "src" in v), None)
            if not img:
                continue
            try:
                raw = ctx.http.get_bytes(img["src"], force=True)
            except Exception:  # noqa: BLE001
                continue
            objs = _objects(row)
            data = _draw_overlay(raw, objs) if objs else raw
            yield Candidate(
                title=f"{ds.split('/')[-1]} sample {r['row_idx']}" + (" (annotations overlaid)" if objs else ""), domain=domain, subtype=subtype,
                source_name="Hugging Face Hub", source_url=f"https://huggingface.co/datasets/{ds}/viewer/{sp['config']}/{sp['split']}?row={r['row_idx']}",
                license=lic, author=ds.split("/")[0], file_url=None, data=data, format="jpg", pattern="overlay" if objs else "photo", scale="n/a" if domain == "cv" else "building",
                applies_to=applies, notes=note + (" Overlay drawn by reflib from the dataset's own annotations." if objs else ""),
                attribution_text=f"{ds} (row {r['row_idx']}) by {ds.split('/')[0]}, {lic}, https://huggingface.co/datasets/{ds}",
            )
