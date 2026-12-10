"""Open Practice Library (content CC BY 4.0): practice images for service blueprints, value stream maps, event storming, etc."""
import re
from ._repo import Repo

SOURCE = "opl"
DOMAINS = ["workflow", "diagrams"]
REPO = "openpracticelibrary/openpracticelibrary"
PICKS = {  # practice slug -> (domain, subtype, pattern, note)
    "service-blueprint": ("workflow", "service-blueprint", "swimlane", "Service blueprint with frontstage/backstage lanes and line of visibility."),
    "rapid-value-stream-mapping": ("workflow", "value-stream-map", "flow", "Value stream map with process boxes, wait times and lead-time ladder."),
    "event-storming": ("workflow", "flowchart", "timeline", "Event storming wall: orange events on a timeline with pivotal events."),
    "impact-mapping": ("diagrams", "hub-and-spoke", "hierarchy", "Impact map: goal → actors → impacts → deliverables tree."),
    "target-outcomes": ("diagrams", "governance-tiers", "hierarchy", "Outcome hierarchy framing."),
    "team-api": ("diagrams", "org-chart", "matrix", "Team API canvas."),
    "mobius-loop": ("workflow", "flowchart", "radial", "Mobius loop: discovery/delivery as a continuous figure-eight."),
    "user-story-mapping": ("workflow", "journey-map", "matrix", "Story map: backbone across the top, slices below."),
    "empathy-mapping": ("diagrams", "conceptual", "matrix", "Four-quadrant empathy map."),
    "kanban": ("workflow", "swimlane", "swimlane", "Kanban board columns as vertical lanes."),
}
IMG = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)|coverImage:\s*([^\s]+)")


def collect(ctx):
    repo = Repo(ctx, REPO)
    for slug, (domain, subtype, pattern, note) in PICKS.items():
        if ctx.remaining(domain) <= 0:
            continue
        md_rel = next((p for p in repo.files(f"src/pages/practice/{slug}*.md")), None)
        if not md_rel:
            continue
        md = repo.read(md_rel).decode("utf-8", "replace")
        imgs = [a or b for a, b in IMG.findall(md)]
        imgs = [i for i in imgs if re.search(r"\.(png|jpe?g|svg)$", i, re.I)]
        if not imgs:
            continue
        img = imgs[0].lstrip("/")
        rel = img if repo.exists(img) else ("static/" + img if repo.exists("static/" + img) else None)
        if not rel:
            continue
        title_m = re.search(r"^title:\s*(.+)$", md, re.M)
        c = repo.candidate(rel, title=f"OPL: {title_m.group(1).strip().strip(chr(34)) if title_m else slug}", domain=domain, subtype=subtype, license="CC-BY-4.0",
                           author="Open Practice Library contributors (Red Hat Open Innovation Labs)", pattern=pattern, scale="n/a", applies_to=["governance"],
                           notes=note, source_name="Open Practice Library")
        c.source_url = f"https://openpracticelibrary.com/practice/{slug}/"
        yield c
