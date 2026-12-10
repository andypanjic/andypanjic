"""C4 model example diagrams (CC BY 4.0, c4model.com)."""
import re
from ..items import Candidate

SOURCE = "c4model"
DOMAINS = ["diagrams"]
PAGE = "https://c4model.com/diagrams"
PICKS = {"Context": "System context: the outermost C4 level.", "Containers": "Container diagram: applications and data stores inside the boundary.",
         "Components": "Component diagram inside one container.", "Deployment": "Deployment diagram: nodes and infrastructure.",
         "SystemLandscape": "System landscape across an enterprise.", "Dynamic": "Dynamic diagram: numbered interactions."}


def collect(ctx):
    html = ctx.http.get_text(PAGE)
    imgs = set(re.findall(r'(?:src|href)="(/images/examples/[^"]+\.(?:png|svg))"', html))
    for key, note in PICKS.items():
        if ctx.remaining("diagrams") <= 0:
            break
        src = next((i for i in imgs if key.lower() in i.lower()), None)
        if not src:
            continue
        yield Candidate(title=f"C4 model: {key} diagram example", domain="diagrams", subtype="system-architecture", source_name="C4 model",
                        source_url=PAGE, license="CC-BY-4.0", author="Simon Brown (c4model.com)", file_url="https://c4model.com" + src,
                        format=src.rsplit(".", 1)[-1].lower(), pattern="network", scale="n/a", applies_to=["architecture", "governance"], notes=note)
