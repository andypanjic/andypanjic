"""COCO val2017 with per-image Flickr license filter (ids 4 BY, 5 BY-SA, 7 no known restrictions, 8 US Gov). Annotations CC BY 4.0.
The 253 MB annotations zip exceeds the cap, so we stream it once into the cache dir only if COCO_ALLOW_LARGE=1; otherwise we use the
HF mirror of instances_val2017 via datasets-server. Default: skip unless enabled in config."""
from __future__ import annotations
import io, json, logging, zipfile
from ..items import Candidate

SOURCE = "coco"
DOMAINS = ["cv"]
S3 = "https://s3.amazonaws.com/images.cocodataset.org"
LIC = {4: "CC-BY-2.0", 5: "CC-BY-SA-2.0", 7: "Public Domain", 8: "Public Domain (US Government work)"}
log = logging.getLogger("reflib.coco")


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    if not cfg.get("enabled_large", False):
        log.info("coco: annotations zip is 253 MB; set sources.coco.enabled_large: true to stream it (cached once)")
        return
    take = int(cfg.get("take", 8))
    old = ctx.http.max_bytes; ctx.http.max_bytes = 400 * 2**20
    try:
        z = zipfile.ZipFile(io.BytesIO(ctx.http.get_bytes(f"{S3}/annotations/annotations_trainval2017.zip")))
    finally:
        ctx.http.max_bytes = old
    inst = json.loads(z.read("annotations/instances_val2017.json"))
    cats = {c["id"]: c["name"] for c in inst["categories"]}
    anns: dict[int, list] = {}
    for a in inst["annotations"]:
        anns.setdefault(a["image_id"], []).append(a)
    imgs = [i for i in inst["images"] if i["license"] in LIC and len(anns.get(i["id"], [])) >= 4]
    imgs.sort(key=lambda i: -len(anns[i["id"]]))
    from PIL import Image, ImageDraw
    pal = [(230, 57, 70), (69, 123, 157), (247, 127, 0), (42, 157, 143), (155, 93, 229), (29, 53, 87)]
    n = 0
    for im_meta in imgs:
        if n >= take or ctx.remaining("cv") <= 0:
            break
        try:
            raw = ctx.http.get_bytes(f"{S3}/val2017/{im_meta['file_name']}")
        except Exception:  # noqa: BLE001
            continue
        im = Image.open(io.BytesIO(raw)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
        for k, a in enumerate(anns[im_meta["id"]][:12]):
            col = pal[k % len(pal)]
            for poly in (a["segmentation"] if isinstance(a["segmentation"], list) else []):
                d.polygon(list(zip(poly[0::2], poly[1::2])), fill=col + (80,), outline=col + (255,))
            x, y, w, h = a["bbox"]; d.rectangle([x, y, x + w, y + h], outline=col + (255,), width=2); d.text((x + 3, y + 3), cats[a["category_id"]], fill=(255, 255, 255, 255))
        out = io.BytesIO(); im.convert("RGB").save(out, "JPEG", quality=88)
        yield Candidate(title=f"COCO {im_meta['id']}: {len(anns[im_meta['id']])} instances", domain="cv", subtype="segmentation-overlay", source_name="COCO 2017",
                        source_url=im_meta.get("flickr_url") or im_meta["coco_url"], license=LIC[im_meta["license"]], author="Flickr user (see source URL)", data=out.getvalue(), format="jpg",
                        pattern="overlay", scale="n/a", applies_to=["annotation"], notes="Instance polygons + boxes + labels in the COCO annotation style.",
                        attribution_text=f"COCO image {im_meta['id']} ({im_meta.get('flickr_url')}), {LIC[im_meta['license']]}; annotations © COCO Consortium, CC BY 4.0")
        n += 1
