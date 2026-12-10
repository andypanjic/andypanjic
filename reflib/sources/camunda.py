"""Camunda BPM examples (Apache-2.0): realistic business processes with layout, several with PNG renders."""
from pathlib import Path
from ._repo import Repo

SOURCE = "camunda"
DOMAINS = ["workflow"]
REPO = "camunda/camunda-bpm-examples"
PREFER = ["order-handling", "loanApproval", "invoice", "pizza", "twitter", "insurance", "onboarding", "payment", "shipping", "approval"]


def collect(ctx):
    repo = Repo(ctx, REPO)
    files = [p for p in repo.files("*.bpmn") if "/test/" not in p]
    cfg = ctx.cfg.source(SOURCE); take = int(cfg.get("take", 8))
    files.sort(key=lambda p: next((i for i, k in enumerate(PREFER) if k.lower() in p.lower()), 99))
    seen_stems = set(); n = 0
    for rel in files:
        stem = Path(rel).stem.lower()
        if stem in seen_stems or n >= take or ctx.remaining("workflow") <= 0:
            continue
        data = repo.read(rel)
        if b"BPMNDiagram" not in data:  # no layout -> cannot render
            continue
        seen_stems.add(stem); n += 1
        png = next((p for p in repo.files(str(Path(rel).parent) + "/*.png")), None)
        yield repo.candidate(rel, title=f"Camunda example: {Path(rel).stem.replace('-', ' ').replace('_', ' ')}", domain="workflow", subtype="bpmn",
                             license="Apache-2.0", author="Camunda Services GmbH", pattern="swimlane" if b"<bpmn:lane" in data or b"<lane" in data or b"participant" in data else "flow",
                             scale="n/a", applies_to=["governance"], notes="Production-style process from Camunda's example set; shows service tasks, gateways and error handling.",
                             source_name="Camunda BPMN examples", preview_rel=png, data=data)
