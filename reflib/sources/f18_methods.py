"""18F Methods (CC0 / US public domain): service blueprint example and related method diagrams."""
import re
from ..items import Candidate

SOURCE = "f18_methods"
DOMAINS = ["workflow"]
PAGES = {
    "https://guides.18f.org/methods/service-blueprint-example/": ("18F service blueprint example", "service-blueprint", "swimlane", "Government service blueprint: user actions, frontstage, backstage, support processes; the clearest open example."),
    "https://guides.18f.org/methods/decide/service-blueprint/": ("18F method: service blueprint", "service-blueprint", "swimlane", "Method page figure for service blueprinting."),
    "https://guides.18f.org/methods/decide/journey-mapping/": ("18F method: journey mapping", "journey-map", "timeline", "Journey map figure."),
    "https://guides.18f.org/methods/decide/kj-method/": ("18F method: KJ method", "flowchart", "matrix", "Affinity clustering figure."),
}


def collect(ctx):
    for page, (title, subtype, pattern, note) in PAGES.items():
        if ctx.remaining("workflow") <= 0:
            break
        html = ctx.http.get_text(page)
        imgs = re.findall(r'<img[^>]+src="([^"]+\.(?:svg|png|jpg))"', html)
        imgs = [i for i in imgs if "logo" not in i.lower() and "icon" not in i.lower()]
        if not imgs:
            continue
        src = imgs[0]
        if src.startswith("/"):
            src = "https://guides.18f.org" + src
        yield Candidate(title=title, domain="workflow", subtype=subtype, source_name="18F Methods", source_url=page, license="CC0-1.0",
                        author="18F, U.S. General Services Administration", file_url=src, format=src.rsplit(".", 1)[-1].lower(), pattern=pattern, scale="n/a",
                        applies_to=["governance", "wayfinding"], notes=note,
                        attribution_text=f"{title}, 18F (GSA), public domain / CC0, {page}")
