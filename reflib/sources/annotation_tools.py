"""Annotation-tool documentation screenshots: CVAT (MIT) and Label Studio (Apache-2.0). Shows annotation UI styles."""
from ._repo import Repo

SOURCE = "annotation_tools"
DOMAINS = ["cv"]
PICK_WORDS = ["polygon", "segmentation", "bounding", "bbox", "mask", "keypoint", "cuboid", "3d", "skeleton", "track"]


def collect(ctx):
    for repo_name, branch, lic, author, glob, src in [("cvat-ai/cvat", "develop", "MIT", "CVAT.ai", "site/content/en/images/*.png", "CVAT docs"),
                                                      ("HumanSignal/label-studio", "develop", "Apache-2.0", "HumanSignal (Label Studio)", "docs/themes/*/source/images/*.png", "Label Studio docs")]:
        repo = Repo(ctx, repo_name, branch)
        files = [p for p in repo.files(glob) if any(w in p.lower() for w in PICK_WORDS)]
        files.sort(key=lambda p: next((i for i, w in enumerate(PICK_WORDS) if w in p.lower()), 99))
        n = 0
        for rel in files:
            if n >= int(ctx.cfg.source(SOURCE).get("per_tool", 4)) or ctx.remaining("cv") <= 0:
                break
            yield repo.candidate(rel, title=f"{src}: {rel.split('/')[-1][:-4].replace('_', ' ').replace('-', ' ')}", domain="cv", subtype="annotation-style", license=lic, author=author,
                                 pattern="overlay", scale="n/a", applies_to=["annotation"], notes="Annotation UI screenshot; reference for label chrome, handles and colour coding.", source_name=src)
            n += 1
