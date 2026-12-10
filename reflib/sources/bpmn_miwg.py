"""OMG BPMN MIWG test suite reference models (CC BY 3.0): canonical .bpmn with reference .png renders."""
from ._repo import Repo

SOURCE = "bpmn_miwg"
DOMAINS = ["workflow"]
REPO = "bpmn-miwg/bpmn-miwg-test-suite"
NOTES = {
    "A.1.0": "Minimal start-task-end sequence; the baseline BPMN layout.",
    "A.2.0": "Exclusive gateway split and merge.",
    "A.3.0": "Sub-process with boundary event.",
    "A.4.0": "Two pools with message flows: the simplest collaboration.",
    "A.4.1": "Collaboration with collapsed pool.",
    "B.1.0": "Richer process: lanes, data objects, annotations, intermediate events.",
    "B.2.0": "Multi-pool collaboration with lanes, groups and data stores: the densest reference sheet.",
    "C.1.0": "Order-to-cash style end-to-end process across departments.",
    "C.2.0": "Event-driven process with timers and escalation.",
    "C.3.0": "Call activities and reusable sub-processes.",
    "C.4.0": "Loop and multi-instance markers.",
}


def collect(ctx):
    repo = Repo(ctx, REPO)
    refs = sorted(p for p in repo.files("Reference/*.bpmn"))
    cfg = ctx.cfg.source(SOURCE)
    picks = cfg.get("picks") or list(NOTES)
    for rel in refs:
        name = rel.split("/")[-1][:-5]
        if name not in picks or ctx.remaining("workflow") <= 0:
            continue
        png = f"Reference/{name}.png"
        lanes = b"bpmn:lane" in repo.read(rel) or b"<lane " in repo.read(rel)
        yield repo.candidate(rel, title=f"BPMN MIWG reference {name}", domain="workflow", subtype="bpmn", license="CC-BY-3.0",
                             license_url="https://creativecommons.org/licenses/by/3.0/", author="OMG BPMN Model Interchange Working Group",
                             pattern="swimlane" if lanes or "A.4" in name or "B." in name else "flow", scale="n/a",
                             applies_to=["governance"], notes=NOTES.get(name, "MIWG reference model."),
                             source_name="BPMN MIWG test suite", preview_rel=png if repo.exists(png) else None)
