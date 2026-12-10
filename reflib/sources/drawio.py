"""draw.io built-in templates (jgraph/drawio, Apache-2.0). Editable .xml (mxfile) with shipped .png previews."""
from __future__ import annotations
from pathlib import Path

from ._repo import Repo

SOURCE = "drawio"
DOMAINS = ["diagrams", "workflow"]
REPO, BRANCH = "jgraph/drawio", "dev"
TPL = "src/main/webapp/templates/"

# Curated picks: template path (relative to templates/) -> classification. "Curate, don't hoard".
PICKS = {
    "business/org_chart.xml":        ("diagrams", "org-chart", "hierarchy", "n/a", ["governance"], "Clean three-tier org chart; good baseline hierarchy template."),
    "business/bpmn.xml":             ("workflow", "bpmn", "swimlane", "n/a", ["governance"], "BPMN pool/lane layout with gateways; reference for swimlane spacing."),
    "business/swimlane.xml":         ("workflow", "swimlane", "swimlane", "n/a", ["governance"], "Cross-functional flowchart in horizontal lanes."),
    "business/cross_functional_flowchart.xml": ("workflow", "swimlane", "swimlane", "n/a", ["governance"], "Cross-functional process with phases on one axis and roles on the other."),
    "business/value_chain.xml":      ("workflow", "value-stream-map", "flow", "n/a", ["governance"], "Porter-style value chain; a compact flow template."),
    "business/archimate.xml":        ("diagrams", "system-architecture", "hierarchy", "n/a", ["governance", "architecture"], "ArchiMate layered view: business, application, technology tiers."),
    "business/pyramid.xml":          ("diagrams", "governance-tiers", "pyramid", "n/a", ["governance"], "Pyramid tiers; direct analogue for governance-tier diagrams."),
    "business/business_model_canvas.xml": ("diagrams", "conceptual", "matrix", "n/a", ["governance"], "Canvas grid; a matrix layout reference."),
    "business/swot.xml":             ("diagrams", "conceptual", "matrix", "n/a", ["governance"], "2x2 matrix template."),
    "business/mind_map.xml":         ("diagrams", "hub-and-spoke", "radial", "n/a", ["governance"], "Radial mind map; hub-and-spoke reference."),
    "network/hub_spoke.xml":         ("diagrams", "hub-and-spoke", "hub-and-spoke", "n/a", ["governance", "architecture"], "Literal hub-and-spoke network layout."),
    "network/office_network.xml":    ("diagrams", "network", "network", "building", ["architecture"], "Office network topology; good icon-and-link styling."),
    "software/c4_model.xml":         ("diagrams", "system-architecture", "network", "n/a", ["architecture"], "C4 container diagram in draw.io shapes."),
    "software/sequence_diagram.xml": ("workflow", "sequence", "swimlane", "n/a", ["governance"], "UML sequence lifelines; vertical swimlane variant."),
    "cloud/aws_3_tier.xml":          ("diagrams", "system-architecture", "network", "n/a", ["architecture"], "Three-tier cloud architecture with grouped zones."),
    "cloud/azure_hub_spoke.xml":     ("diagrams", "hub-and-spoke", "hub-and-spoke", "n/a", ["architecture", "governance"], "Hub-and-spoke cloud network topology."),
    "flowcharts/basic_flowchart.xml": ("workflow", "flowchart", "flow", "n/a", ["governance"], "Canonical flowchart shapes and spacing."),
    "flowcharts/decision_flowchart.xml": ("workflow", "flowchart", "flow", "n/a", ["governance"], "Decision-heavy flowchart."),
    "charts/gantt.xml":              ("construction", "schedule", "timeline", "n/a", ["scheduling"], "Editable Gantt template."),
    "maps/office_floor_plan.xml":    ("design", "interior", "plan", "building", ["site planning"], "Furniture-level floor plan from draw.io's floorplan shape library."),
    "layout/floorplan.xml":          ("design", "interior", "plan", "building", ["site planning"], "Floor plan layout template."),
    "engineering/electrical.xml":    ("aec", "detail", "schematic", "detail", ["architecture"], "Schematic drawing conventions."),
    "venn/venn_3.xml":               ("diagrams", "conceptual", "overlay", "n/a", ["governance"], "Overlapping sets; overlay pattern."),
    "tables/raci.xml":               ("diagrams", "raci-matrix", "matrix", "n/a", ["governance"], "RACI responsibility matrix."),
}


def collect(ctx):
    repo = Repo(ctx, REPO, BRANCH)
    tpls = set(p[len(TPL):] for p in repo.files(TPL + "*/*.xml"))
    cfg = ctx.cfg.source(SOURCE)
    picks = dict(PICKS); picks.update({k: tuple(v) for k, v in (cfg.get("extra_picks") or {}).items()})
    # fuzzy-match pick names to the actual template list (names drift between releases)
    for want, (domain, subtype, pattern, scale, applies, note) in picks.items():
        folder, stem = want.split("/", 1); stem = Path(stem).stem
        cands = [t for t in tpls if t.startswith(folder + "/") and stem.split("_")[0] in Path(t).stem]
        exact = [t for t in cands if Path(t).stem == stem]
        rel = (exact or cands or [None])[0]
        if not rel or ctx.remaining(domain) <= 0:
            continue
        preview = TPL + rel[:-4] + ".png"
        yield repo.candidate(
            TPL + rel, title=f"draw.io template: {folder} / {Path(rel).stem.replace('_', ' ')}", domain=domain, subtype=subtype,
            license="Apache-2.0", author="JGraph Ltd (draw.io)", pattern=pattern, scale=scale, applies_to=applies, notes=note,
            source_name="draw.io templates", preview_rel=preview if repo.exists(preview) else None, fmt="drawio",
        )
