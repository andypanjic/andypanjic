"""US Access Board ADA Standards figures (public domain): GIFs with full alt-text captions, plus DWG set (linked)."""
import re
from ..items import Candidate

SOURCE = "access_board"
DOMAINS = ["design", "people", "qsr"]
PAGE = "https://www.access-board.gov/ada/"
# figure id substrings -> (domain, subtype, applies, note). Figure numbers follow the 2010 Standards chapters.
PICKS = {
    "Figure 304.3": ("people", "accessibility-clearance", ["circulation"], "Turning space: 60 in circle and T-shaped turn."),
    "Figure 305": ("people", "accessibility-clearance", ["circulation"], "Clear floor or ground space and approach positions."),
    "Figure 306": ("people", "accessibility-clearance", ["circulation"], "Toe and knee clearance profiles."),
    "Figure 308": ("design", "accessibility-figure", ["wayfinding"], "Reach ranges, forward and side."),
    "Figure 403.5": ("people", "accessibility-clearance", ["circulation"], "Accessible route clear width and passing space."),
    "Figure 404.2.4": ("people", "accessibility-clearance", ["circulation"], "Maneuvering clearances at doors: the canonical door-approach matrix."),
    "Figure 405": ("design", "accessibility-figure", ["circulation"], "Ramp runs, landings and handrails."),
    "Figure 703": ("design", "signage-wayfinding", ["wayfinding"], "Sign character height, tactile characters and mounting location."),
    "Figure 904": ("qsr", "queuing", ["queuing", "dining room"], "Sales and service counter heights and approach."),
    "Figure 902": ("qsr", "dining-room-layout", ["dining room"], "Dining surface knee and toe clearance."),
    "Figure 226": ("qsr", "dining-room-layout", ["dining room"], "Dining and work surfaces."),
}


def collect(ctx):
    html = ctx.http.get_text(PAGE)
    imgs = re.findall(r'<img[^>]+src="(/images/ada-aba/standards/[^"]+\.gif)"[^>]*alt="([^"]*)"', html)
    seen = set()
    for src, alt in imgs:
        key = next((k for k in PICKS if alt.startswith(k) or k in alt[:24]), None)
        if not key or key in seen:
            continue
        domain, subtype, applies, note = PICKS[key]
        if ctx.remaining(domain) <= 0:
            continue
        seen.add(key)
        url = "https://www.access-board.gov" + src
        yield Candidate(title=f"ADA Standards {alt[:90]}", domain=domain, subtype=subtype, source_name="US Access Board", source_url=PAGE + "#" + key.split()[-1].split(".")[0],
                        license="Public Domain (US Government work)", author="U.S. Access Board", file_url=url, format="gif", pattern="detail", scale="detail",
                        applies_to=applies, notes=note + " Alt text carries the full figure description.",
                        attribution_text=f"{alt[:120]}, 2010 ADA Standards for Accessible Design, U.S. Access Board, public domain, {url}")
