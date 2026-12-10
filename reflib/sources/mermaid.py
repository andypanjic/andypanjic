"""Mermaid syntax docs (MIT): fenced ```mermaid examples -> .mmd files, rendered headlessly."""
from __future__ import annotations
import re

from ._repo import Repo

SOURCE = "mermaid"
DOMAINS = ["diagrams", "workflow", "construction"]
REPO, BRANCH = "mermaid-js/mermaid", "develop"
DOCS = "packages/docs/syntax/"
# page -> (domain, subtype, pattern, applies_to, how many examples, note)
PICKS = {
    "flowchart.md":     ("workflow", "flowchart", "flow", ["governance"], 3, "Flowchart with subgraphs; shows grouping and direction control."),
    "swimlanes.md":     ("workflow", "swimlane", "swimlane", ["governance"], 3, "Native swimlane syntax (beta); lanes as first-class containers."),
    "sequenceDiagram.md": ("workflow", "sequence", "swimlane", ["governance"], 2, "Lifelines and messages; vertical swimlane reference."),
    "userJourney.md":   ("workflow", "journey-map", "timeline", ["wayfinding"], 1, "Journey map with per-step satisfaction score."),
    "gantt.md":         ("construction", "schedule", "timeline", ["scheduling"], 2, "Gantt with sections, milestones and dependencies."),
    "block.md":         ("diagrams", "governance-tiers", "matrix", ["governance"], 3, "Block-beta grids; the right tool for tier and RACI layouts."),
    "architecture.md":  ("diagrams", "system-architecture", "network", ["architecture"], 2, "Architecture-beta with groups and edges."),
    "c4.md":            ("diagrams", "system-architecture", "network", ["architecture"], 2, "C4 context/container diagrams in Mermaid."),
    "mindmap.md":       ("diagrams", "hub-and-spoke", "radial", ["governance"], 1, "Radial hub-and-spoke mind map."),
    "stateDiagram.md":  ("workflow", "flowchart", "flow", ["governance"], 1, "State machine; compact flow notation."),
    "timeline.md":      ("construction", "phasing", "timeline", ["phasing"], 1, "Horizontal timeline; phasing narrative."),
    "entityRelationshipDiagram.md": ("diagrams", "conceptual", "network", ["architecture"], 1, "ER diagram; relationship notation."),
}
FENCE = re.compile(r"```mermaid(?:-example)?\s*\n(.*?)```", re.S)


def collect(ctx):
    repo = Repo(ctx, REPO, BRANCH)
    for page, (domain, subtype, pattern, applies, n, note) in PICKS.items():
        rel = DOCS + page
        if not repo.exists(rel):
            continue
        md = repo.read(rel).decode("utf-8", "replace")
        blocks = [b.strip() for b in FENCE.findall(md) if len(b.strip().splitlines()) >= 4]
        # prefer richer examples: more lines, skip ones with 'config' front-matter
        blocks = sorted(set(blocks), key=lambda b: -len(b.splitlines()))[: n]
        for i, src in enumerate(blocks, start=1):
            if ctx.remaining(domain) <= 0:
                break
            title = f"Mermaid {page[:-3]} example {i}"
            c = repo.candidate(rel, title=title, domain=domain, subtype=subtype, license="MIT", author="Mermaid contributors",
                               pattern=pattern, scale="n/a", applies_to=applies, notes=note, source_name="Mermaid docs",
                               fmt="mmd", data=src.encode())
            c.file_url = None  # the .mmd is extracted, not a repo file; keep the docs page as source_url
            c.source_url = f"{repo.blob_url(rel)}#example-{i}"
            yield c
