"""Excalidraw community libraries (MIT). libraries.json gives name/authors/preview per .excalidrawlib."""
from __future__ import annotations
import json

from ._repo import Repo

SOURCE = "excalidraw"
DOMAINS = ["diagrams", "design", "workflow"]
REPO = "excalidraw/excalidraw-libraries"

# name substrings -> classification; everything else is skipped (curate)
PICKS = [
    ("system design",      "diagrams", "system-architecture", "network", ["architecture"], "Hand-drawn system-design component set."),
    ("software architecture", "diagrams", "system-architecture", "network", ["architecture"], "Architecture shapes with sketchy style."),
    ("aws",                "diagrams", "system-architecture", "icon-set", ["architecture"], "Cloud service icon set for architecture sketches."),
    ("azure",              "diagrams", "system-architecture", "icon-set", ["architecture"], "Cloud service icon set for architecture sketches."),
    ("network",            "diagrams", "network", "icon-set", ["architecture"], "Network device icons."),
    ("data flow",          "workflow", "flowchart", "flow", ["governance"], "Data-flow diagram primitives."),
    ("flowchart",          "workflow", "flowchart", "flow", ["governance"], "Flowchart shapes."),
    ("user journey",       "workflow", "journey-map", "timeline", ["wayfinding"], "Journey-map building blocks."),
    ("wireframe",          "design", "interior", "schematic", ["wayfinding"], "Low-fi UI frames; useful for signage mockups."),
    ("furniture",          "design", "interior", "plan", ["site planning", "dining room"], "Top-down furniture symbols for room layouts."),
    ("floor plan",         "design", "interior", "plan", ["site planning", "dining room"], "Floor-plan symbols."),
    ("people",             "people", "circulation-diagram", "icon-set", ["circulation"], "Human figures for circulation and wayfinding sketches."),
    ("org",                "diagrams", "org-chart", "hierarchy", ["governance"], "Org/hierarchy shapes."),
    ("team topologies",    "diagrams", "org-chart", "hierarchy", ["governance"], "Team Topologies team and interaction shapes."),
    ("gantt",              "construction", "schedule", "timeline", ["scheduling"], "Gantt bars."),
    ("kubernetes",         "diagrams", "system-architecture", "icon-set", ["architecture"], "Kubernetes icons."),
]


def collect(ctx):
    repo = Repo(ctx, REPO)
    libs = json.loads(repo.read("libraries.json"))
    cfg = ctx.cfg.source(SOURCE)
    per_pick = int(cfg.get("per_pick", 1))
    used = {}
    for lib in libs:
        name = (lib.get("name") or "").lower(); desc = (lib.get("description") or "").lower()
        for key, domain, subtype, pattern, applies, note in PICKS:
            if key in name or key in desc:
                if used.get(key, 0) >= per_pick or ctx.remaining(domain) <= 0:
                    break
                rel = "libraries/" + lib["source"]; prev = "libraries/" + lib["preview"] if lib.get("preview") else None
                authors = ", ".join(a.get("name", "") for a in lib.get("authors", []))[:100]
                yield repo.candidate(rel, title=f"Excalidraw library: {lib['name']}", domain=domain, subtype=subtype, license="MIT",
                                     author=authors or "Excalidraw community", pattern=pattern, scale="n/a", applies_to=applies,
                                     notes=note, source_name="Excalidraw libraries", preview_rel=prev, fmt="excalidrawlib")
                used[key] = used.get(key, 0) + 1
                break
