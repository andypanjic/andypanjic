"""buildingSMART official sample IFC files (CC BY 4.0). We keep one discipline set per schema and render previews with IfcOpenShell when available."""
from pathlib import Path
from ._repo import Repo

SOURCE = "buildingsmart_ifc"
DOMAINS = ["aec"]
REPO = "buildingSMART/Sample-Test-Files"
DISC = {
    "Building-Architecture": ("plan", "Architectural model: walls, slabs, openings; the base layer for coordination views."),
    "Building-Structural": ("axonometric", "Structural frame as a separate discipline model."),
    "Building-Hvac": ("axonometric", "HVAC distribution; overlay against architecture for clash views."),
    "Building-Plumbing": ("axonometric", "Plumbing discipline model."),
    "Building-Electrical": ("axonometric", "Electrical discipline model."),
    "Building-Landscaping": ("plan", "Site/landscaping IFC; links AEC to landscape."),
    "Infra-Bridge": ("axonometric", "IFC 4.3 bridge: alignment-based infrastructure modelling."),
}


def collect(ctx):
    repo = Repo(ctx, REPO)
    cfg = ctx.cfg.source(SOURCE)
    schemas = cfg.get("schemas") or ["IFC 4.0.2.1 (IFC 4 ADD2 TC1)", "IFC 4.3.2.0 (IFC 4.3 ADD2)"]
    for rel in sorted(repo.files("*.ifc")):
        if not any(rel.startswith(s) for s in schemas) or ctx.remaining("aec") <= 0:
            continue
        stem = Path(rel).stem
        if stem not in DISC:
            continue
        pattern, note = DISC[stem]
        schema = rel.split("/")[0].split(" (")[0]
        yield repo.candidate(rel, title=f"{stem.replace('-', ' ')} ({schema})", domain="aec", subtype="ifc-model", license="CC-BY-4.0",
                             author="buildingSMART International", pattern=pattern, scale="building",
                             applies_to=["architecture", "reality capture"], notes=note, source_name="buildingSMART Sample-Test-Files")
