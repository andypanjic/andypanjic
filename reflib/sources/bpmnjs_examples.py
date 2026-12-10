"""bpmn-io/bpmn-js-examples (MIT): the pizza collaboration and friends."""
from pathlib import Path
from ._repo import Repo

SOURCE = "bpmnjs_examples"
DOMAINS = ["workflow"]
REPO, BRANCH = "bpmn-io/bpmn-js-examples", "main"
PICKS = {
    "colors/resources/pizza-collaboration.bpmn": "Two-pool collaboration (customer / pizza vendor) with message flows and colour coding.",
    "deep-linking/resources/nested-subprocesses.bpmn": "Nested sub-processes; drill-down structure.",
    "commenting/resources/pizza-collaboration-annotated.bpmn": "Annotated collaboration; shows comment overlays.",
}


def collect(ctx):
    repo = Repo(ctx, REPO, BRANCH)
    for rel, note in PICKS.items():
        if not repo.exists(rel) or ctx.remaining("workflow") <= 0:
            continue
        yield repo.candidate(rel, title=f"bpmn-js example: {Path(rel).stem.replace('-', ' ')}", domain="workflow", subtype="bpmn", license="MIT",
                             author="bpmn.io / Camunda", pattern="swimlane", scale="n/a", applies_to=["governance"], notes=note,
                             source_name="bpmn-js examples")
