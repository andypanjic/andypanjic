"""NASA 3D Resources (US Government work): GLB models with PNG previews. Tree via git, files via raw URLs."""
from pathlib import Path
from urllib.parse import quote
from ..items import Candidate
from ._repo import Repo

SOURCE = "nasa3d"
DOMAINS = ["3d"]
REPO = "nasa/NASA-3D-Resources"
PICKS = ["70-meter Dish", "Launch Pad", "Vehicle Assembly Building", "Crawler", "ISS", "Gateway", "Habitat", "Hangar", "Mobile Launcher", "Shuttle"]


def collect(ctx):
    repo = Repo(ctx, REPO)
    cfg = ctx.cfg.source(SOURCE); take = int(cfg.get("take", 8)); n = 0
    glbs = [p for p in repo.files("3D Models/*/*.glb")]
    glbs.sort(key=lambda p: next((i for i, k in enumerate(cfg.get("picks") or PICKS) if k.lower() in p.lower()), 99))
    for rel in glbs:
        if n >= take or ctx.remaining("3d") <= 0:
            break
        folder = str(Path(rel).parent)
        pngs = repo.files(folder + "/*.png") + repo.files(folder + "/*.jpg")
        raw = f"https://raw.githubusercontent.com/{REPO}/{repo.sha}/" + quote(rel)
        yield Candidate(
            title=f"NASA: {Path(rel).parent.name}", domain="3d", subtype="mesh", source_name="NASA 3D Resources",
            source_url=f"https://github.com/{REPO}/tree/{repo.sha}/" + quote(folder), license="Public Domain (US Government work)",
            author="NASA", file_url=raw, preview_url=(f"https://raw.githubusercontent.com/{REPO}/{repo.sha}/" + quote(pngs[0])) if pngs else None,
            format="glb", pattern="mesh", scale="building" if any(k in rel.lower() for k in ("building", "pad", "hangar", "launcher", "dish")) else "object",
            applies_to=["reality capture", "architecture"], notes="Facility-scale engineering model; useful for large-structure massing references.",
        )
        n += 1
