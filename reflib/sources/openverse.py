"""Openverse image search (per-result CC license; license_type=commercial,modification excludes NC/ND). Discovery index, used sparingly."""
import logging
from ..items import Candidate

SOURCE = "openverse"
DOMAINS = ["qsr", "design", "people"]
API = "https://api.openverse.org/v1/images/"
LIC = {"cc0": "CC0-1.0", "pdm": "Public Domain", "by": "CC-BY-{v}", "by-sa": "CC-BY-SA-{v}"}
log = logging.getLogger("reflib.openverse")
DEFAULT = [("drive-through lane", "qsr", "drive-thru-layout", ["drive-thru"], 3, "Built drive-through lane configuration."),
           ("restaurant kitchen line", "qsr", "kitchen-boh-flow", ["kitchen/BOH"], 3, "Commercial kitchen line as built."),
           ("wayfinding signage", "design", "signage-wayfinding", ["wayfinding"], 4, "Wayfinding sign system in situ."),
           ("pedestrian flow map", "people", "pedestrian-flow", ["circulation"], 3, "Pedestrian count / flow map.")]


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for q, domain, subtype, applies, take, note in [tuple(x) for x in cfg.get("queries", [])] or DEFAULT:
        if ctx.remaining(domain) <= 0:
            continue
        try:
            r = ctx.http.get_json(API, {"q": q, "license_type": "commercial,modification", "page_size": 20, "mature": "false"})
        except Exception as e:  # noqa: BLE001
            log.warning("openverse %r: %s", q, e); continue
        n = 0
        for it in r.get("results", []):
            if n >= take:
                break
            lic = LIC.get(it.get("license", "")); ver = it.get("license_version") or "4.0"
            if not lic:
                continue
            lic = lic.format(v=ver)
            if (it.get("width") or 0) < 800:
                continue
            yield Candidate(title=it.get("title") or q, domain=domain, subtype=subtype, source_name=f"Openverse ({it.get('provider')})", source_url=it.get("foreign_landing_url") or it["url"],
                            license=lic, license_url=it.get("license_url") or "", author=it.get("creator") or "unknown", file_url=it["url"], preview_url=it.get("thumbnail"),
                            format=(it.get("filetype") or it["url"].rsplit(".", 1)[-1].split("?")[0] or "jpg").lower(), pattern="photo" if "map" not in q else "map", scale="site",
                            applies_to=applies, notes=note, attribution_text=it.get("attribution") or "")
            n += 1
