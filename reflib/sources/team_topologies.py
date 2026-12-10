"""Team Topologies shape templates (CC BY-SA 4.0): the clearest open org-structure vocabulary."""
from ._repo import Repo

SOURCE = "team_topologies"
DOMAINS = ["diagrams"]
REPO = "TeamTopologies/Team-Shape-Templates"


def collect(ctx):
    repo = Repo(ctx, REPO)
    xml = next((p for p in repo.files("diagrams.net/*.xml")), None)
    png = next((p for p in repo.files("diagrams.net/*.png")), None)
    if xml and ctx.remaining("diagrams") > 0:
        yield repo.candidate(xml, title="Team Topologies shapes (draw.io)", domain="diagrams", subtype="org-chart", license="CC-BY-SA-4.0", author="Team Topologies (Matthew Skelton, Manuel Pais)",
                             pattern="hierarchy", scale="n/a", applies_to=["governance"], notes="Stream-aligned, platform, enabling and complicated-subsystem team shapes with interaction modes.",
                             source_name="Team Topologies", preview_rel=png, fmt="drawio")
    lib = next((p for p in repo.files("excalidraw/*.excalidrawlib")), None)
    if lib and ctx.remaining("diagrams") > 0:
        yield repo.candidate(lib, title="Team Topologies shapes (Excalidraw)", domain="diagrams", subtype="org-chart", license="CC-BY-SA-4.0", author="Team Topologies (Matthew Skelton, Manuel Pais)",
                             pattern="hierarchy", scale="n/a", applies_to=["governance"], notes="Same shape set as an Excalidraw library.", source_name="Team Topologies", preview_rel=png)
