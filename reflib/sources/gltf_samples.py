"""Khronos glTF-Sample-Assets: per-model SPDX in metadata.json; keep CC0 / CC BY; flag trademark marks."""
import json
from ..items import Candidate

SOURCE = "gltf_samples"
DOMAINS = ["3d"]
RAW = "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/"
PAGE = "https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/"
PICKS = ["ABeautifulGame", "Sponza", "FlightHelmet", "DamagedHelmet", "SciFiHelmet", "Lantern", "WaterBottle", "ToyCar",
         "AntiqueCamera", "GlassHurricaneCandleHolder", "ChairDamaskPurplegold", "SheenChair", "Corset", "BoomBox", "Suzanne", "Duck"]
SPDX_OK = {"CC0-1.0": "CC0-1.0", "CC-BY-4.0": "CC-BY-4.0", "CC-BY-3.0": "CC-BY-3.0", "CC-BY-SA-4.0": "CC-BY-SA-4.0"}


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for name in cfg.get("picks") or PICKS:
        if ctx.remaining("3d") <= 0:
            break
        try:
            meta = ctx.http.get_json(f"{RAW}{name}/metadata.json")
        except Exception:  # noqa: BLE001
            continue
        legal = meta.get("legal", [])
        spdx = [l.get("spdx") for l in legal]
        lic = next((SPDX_OK[s] for s in spdx if s in SPDX_OK), None)
        if not lic or any(s and ("NC" in s or "ND" in s or "EULA" in s) for s in spdx):
            continue
        marks = [l for l in legal if "LegalMark" in (l.get("licenseType") or "") or "mark" in (l.get("licenseType") or "").lower()]
        authors = ", ".join(sorted({l.get("artist") or l.get("owner") or "" for l in legal if l.get("spdx") in SPDX_OK} - {""})) or "Khronos Group"
        glb = f"{RAW}{name}/glTF-Binary/{name}.glb"
        yield Candidate(
            title=meta.get("name", name), domain="3d", subtype="mesh", source_name="Khronos glTF Sample Assets", source_url=f"{PAGE}{name}",
            license=lic, author=authors, file_url=glb, preview_url=f"{RAW}{name}/screenshot/{meta.get('screenshot', 'screenshot/screenshot.jpg').split('/')[-1]}",
            format="glb", pattern="mesh", scale="object", applies_to=["reality capture", "architecture"],
            notes=(meta.get("summary") or "Reference glTF asset.")[:160] + (" Contains trademarked marks; attribute carefully." if marks else ""),
        )
