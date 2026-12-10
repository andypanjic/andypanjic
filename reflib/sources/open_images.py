"""Open Images V7 validation split: CC BY 2.0 images (per-image License column) + CC BY 4.0 masks/boxes, overlaid by us."""
from __future__ import annotations
import csv, io, logging, zipfile
from ..items import Candidate

SOURCE = "open_images"
DOMAINS = ["cv"]
GCS = "https://storage.googleapis.com/openimages"
IMG = "https://open-images-dataset.s3.amazonaws.com/validation/{}.jpg"
log = logging.getLogger("reflib.openimages")
WANT = {"/m/0cgh4": "Building", "/m/01bjv": "Bus", "/m/0k4j": "Car", "/m/01g317": "Person", "/m/07j7r": "Tree", "/m/0ph39": "Crane", "/m/0h8n5zk": "Traffic sign", "/m/01prls": "Land vehicle", "/m/0hnnb": "Building (house)"}


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE); take = int(cfg.get("take", 10))
    classes = {r[0]: r[1] for r in csv.reader(io.StringIO(ctx.http.get_text(f"{GCS}/v7/oidv7-class-descriptions-boxable.csv")))}
    want = {k for k, v in classes.items() if v in set((cfg.get("classes") or list(WANT.values())))}
    meta_rows = {r["ImageID"]: r for r in csv.DictReader(io.StringIO(ctx.http.get_text(f"{GCS}/2018_04/validation/validation-images-with-rotation.csv")))}
    seg = list(csv.DictReader(io.StringIO(ctx.http.get_text(f"{GCS}/v5/validation-annotations-object-segmentation.csv"))))
    by_img: dict[str, list] = {}
    for r in seg:
        if r["LabelName"] in want:
            by_img.setdefault(r["ImageID"], []).append(r)
    picked = sorted(by_img.items(), key=lambda kv: -len(kv[1]))[: take * 3]
    n = 0
    for iid, anns in picked:
        if n >= take or ctx.remaining("cv") <= 0:
            break
        m = meta_rows.get(iid)
        if not m or "creativecommons.org/licenses/by/2.0" not in (m.get("License") or ""):
            continue
        try:
            img = ctx.http.get_bytes(IMG.format(iid))
        except Exception:  # noqa: BLE001
            continue
        data = _overlay(ctx, img, anns, classes)
        if not data:
            continue
        yield Candidate(
            title=f"Open Images {iid}: {', '.join(sorted({classes[a['LabelName']] for a in anns}))} masks", domain="cv", subtype="segmentation-overlay", source_name="Open Images V7",
            source_url=m.get("OriginalURL") or f"https://storage.googleapis.com/openimages/web/visualizer/index.html?type=segmentation&set=validation&c={anns[0]['LabelName']}&id={iid}",
            license="CC-BY-2.0", author=m.get("Author") or "Flickr user", data=data, format="jpg", pattern="overlay", scale="n/a", applies_to=["annotation", "site planning"],
            notes="Instance masks from Open Images (CC BY 4.0 annotations) rendered over a CC BY 2.0 photo; a clean segmentation-overlay style reference.",
            attribution_text=f"Image {iid} by {m.get('Author') or 'unknown'} ({m.get('OriginalURL')}), CC BY 2.0; masks © Google LLC, CC BY 4.0 (Open Images V7)",
        )
        n += 1


def _overlay(ctx, img_bytes, anns, classes):
    from PIL import Image, ImageDraw
    im = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
    pal = [(230, 57, 70), (69, 123, 157), (247, 127, 0), (42, 157, 143), (155, 93, 229), (29, 53, 87)]
    ok = False
    for i, a in enumerate(anns[:8]):
        mp = a["MaskPath"]; shard = mp[0].lower()
        try:
            z = zipfile.ZipFile(io.BytesIO(ctx.http.get_bytes(f"{GCS}/v5/validation-masks/validation-masks-{shard}.zip")))
            mask = Image.open(io.BytesIO(z.read(mp))).convert("L").resize(im.size)
        except Exception as e:  # noqa: BLE001
            log.info("mask %s: %s", mp, e); continue
        col = Image.new("RGBA", im.size, pal[i % len(pal)] + (110,))
        im = Image.composite(Image.alpha_composite(im, col), im, mask); ok = True
        d = ImageDraw.Draw(im); bb = mask.getbbox()
        if bb:
            d.rectangle(bb, outline=pal[i % len(pal)] + (255,), width=3); d.text((bb[0] + 4, bb[1] + 4), classes.get(a["LabelName"], ""), fill=(255, 255, 255, 255))
    if not ok:
        return None
    out = io.BytesIO(); im.convert("RGB").save(out, "JPEG", quality=88); return out.getvalue()
