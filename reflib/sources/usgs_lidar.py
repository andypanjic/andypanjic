"""USGS 3DEP lidar (public domain): small EPT nodes (~0.5 MB LAZ) from the usgs-lidar-public S3 bucket for point-cloud previews,
plus TNM browse JPGs for larger tiles (link only)."""
from ..items import Candidate

SOURCE = "usgs_lidar"
DOMAINS = ["3d", "cv"]
S3 = "https://usgs-lidar-public.s3.amazonaws.com"
TNM = "https://tnmaccess.nationalmap.gov/api/v1/products"
DEFAULT_PROJECTS = ["USGS_LPC_CO_SoPlatteRiver_Lot5_2013_LAS_2015", "USGS_LPC_TX_Central_B1_2017_LAS_2019", "USGS_LPC_CA_LosAngeles_2016_LAS_2018",
                    "USGS_LPC_NY_NewYorkCity_2017_LAS_2019", "USGS_LPC_IL_Cook_2017_LAS_2019", "USGS_LPC_WA_Seattle_2016_LAS_2018"]


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for proj in cfg.get("projects") or DEFAULT_PROJECTS:
        if ctx.remaining("3d") <= 0:
            break
        try:
            ept = ctx.http.get_json(f"{S3}/{proj}/ept.json")
        except Exception:  # noqa: BLE001
            continue
        for node in cfg.get("nodes") or ["1-0-0-0", "1-1-1-0"]:
            url = f"{S3}/{proj}/ept-data/{node}.laz"
            yield Candidate(
                title=f"3DEP lidar {proj.replace('USGS_LPC_', '').replace('_', ' ')} node {node}", domain="3d", subtype="lidar-tile",
                source_name="USGS 3DEP (EPT on AWS)", source_url=f"{S3}/{proj}/ept.json", license="Public Domain (US Government work)",
                author="U.S. Geological Survey", file_url=url, format="laz", pattern="point-cloud", scale="district",
                applies_to=["reality capture", "deviation detection", "site planning"],
                notes=f"Aerial lidar, {ept.get('points', 0):,} points in project, CRS {str(ept.get('srs', {}).get('horizontal', ''))}; low-resolution octree node for a quick preview.",
                attribution_text=f"USGS 3D Elevation Program lidar, {proj}, public domain, {S3}/{proj}/ept.json",
            )
    for bbox in cfg.get("tnm_bboxes") or []:
        r = ctx.http.get_json(TNM, {"datasets": "Lidar Point Cloud (LPC)", "bbox": bbox, "prodFormats": "LAZ", "max": 2, "outputFormat": "JSON"})
        for it in r.get("items", []):
            if ctx.remaining("3d") <= 0:
                break
            yield Candidate(title=it["title"], domain="3d", subtype="lidar-tile", source_name="USGS National Map (TNM)", source_url=it.get("metaUrl") or it["downloadURL"],
                            license="Public Domain (US Government work)", author="U.S. Geological Survey", file_url=it["downloadURL"], preview_url=it.get("previewGraphicURL"),
                            format="laz", pattern="point-cloud", scale="district", applies_to=["reality capture"], link_only=True,
                            notes=f"Full LPC tile ({it.get('sizeInBytes', 0)/2**20:.0f} MB), linked only; browse image is the USGS preview.")
