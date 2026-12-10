"""Candidate (what a source proposes) and Item (what lands in the manifest)."""
from __future__ import annotations
import csv
import hashlib
import json
import re
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path

MANIFEST_FIELDS = [
    "id", "title", "domain", "subtype", "pattern", "scale", "applies_to", "format", "file_size",
    "source_name", "source_url", "author", "license", "license_url", "attribution_text",
    "retrieved_at", "sha256", "notes",
    # extra, kept at the end so the required columns stay first
    "path", "thumb", "preview_url", "file_url", "link_only",
]

PATTERNS = {"hierarchy", "hub-and-spoke", "swimlane", "matrix", "flow", "pyramid", "plan", "section",
            "elevation", "axonometric", "heatmap", "overlay", "network", "radial", "timeline", "map",
            "point-cloud", "mesh", "photo", "table", "icon-set", "schematic", "detail"}
SCALES = {"detail", "room", "building", "site", "district", "region", "object", "n/a"}

LICENSE_URLS = {
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "CC-BY-2.0": "https://creativecommons.org/licenses/by/2.0/",
    "CC-BY-3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC-BY-SA-2.0": "https://creativecommons.org/licenses/by-sa/2.0/",
    "CC-BY-SA-3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC-BY-SA-4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "Public Domain (US Government work)": "https://www.usa.gov/government-copyright",
    "Public Domain": "https://creativecommons.org/publicdomain/mark/1.0/",
    "PDM-1.0": "https://creativecommons.org/publicdomain/mark/1.0/",
    "MIT": "https://opensource.org/license/mit",
    "Apache-2.0": "https://www.apache.org/licenses/LICENSE-2.0",
    "BSD-3-Clause": "https://opensource.org/license/bsd-3-clause",
    "BSD-2-Clause": "https://opensource.org/license/bsd-2-clause",
    "ODbL-1.0": "https://opendatacommons.org/licenses/odbl/1-0/",
    "GPL-3.0": "https://www.gnu.org/licenses/gpl-3.0.html",
    "LGPL-3.0": "https://www.gnu.org/licenses/lgpl-3.0.html",
    "LGPL-2.1": "https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html",
    "CDLA-Permissive-2.0": "https://cdla.dev/permissive-2-0/",
}
ALLOWED_LICENSE_PREFIXES = ("CC0", "CC-BY-2", "CC-BY-3", "CC-BY-4", "CC-BY-SA", "Public Domain", "PDM",
                            "MIT", "Apache", "BSD", "ODbL", "GPL", "LGPL", "CDLA-Permissive")


def license_ok(lic: str) -> bool:
    lic = lic or ""
    if re.search(r"\bNC\b|NonCommercial|\bND\b|NoDerivs|NoDerivatives", lic, re.I):
        return False
    return lic.startswith(ALLOWED_LICENSE_PREFIXES)


def slugify(s: str, maxlen: int = 60) -> str:
    s = re.sub(r"[^\w\s-]", "", s.lower()).strip()
    s = re.sub(r"[\s_-]+", "-", s)
    return s[:maxlen].strip("-") or "item"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


@dataclass
class Candidate:
    """What a source module yields. file_url may be None for link-only items (>200 MB or web-only)."""
    title: str
    domain: str
    subtype: str
    source_name: str
    source_url: str          # human landing page for the item
    license: str             # SPDX-ish, see LICENSE_URLS
    author: str = ""
    file_url: str | None = None
    preview_url: str | None = None   # source-provided preview image, used for the thumbnail when present
    format: str = ""                 # extension without dot, e.g. "svg", "ifc", "glb"
    pattern: str = "plan"
    scale: str = "site"
    applies_to: list[str] = field(default_factory=list)
    notes: str = ""                  # one line: why this is a strong reference
    license_url: str = ""
    attribution_text: str = ""
    link_only: bool = False          # store metadata + preview + link only
    data: bytes | None = None        # optional in-memory payload (e.g. generated GeoJSON)
    extra: dict = field(default_factory=dict)

    def __post_init__(self):
        if not self.license_url:
            self.license_url = LICENSE_URLS.get(self.license, "")
        if not self.attribution_text:
            who = self.author or self.source_name
            self.attribution_text = f'"{self.title}" by {who}, {self.license}, {self.source_url}'
        if self.pattern not in PATTERNS:
            raise ValueError(f"unknown pattern {self.pattern!r} for {self.title!r}")
        if self.scale not in SCALES:
            raise ValueError(f"unknown scale {self.scale!r} for {self.title!r}")


@dataclass
class Item:
    id: str
    title: str
    domain: str
    subtype: str
    pattern: str
    scale: str
    applies_to: str          # ';'-joined
    format: str
    file_size: int
    source_name: str
    source_url: str
    author: str
    license: str
    license_url: str
    attribution_text: str
    retrieved_at: str
    sha256: str
    notes: str
    path: str                # relative to out_dir, "" for link-only
    thumb: str               # relative to out_dir
    preview_url: str
    file_url: str
    link_only: bool

    @staticmethod
    def from_candidate(c: Candidate, item_id: str, path: str, size: int, sha: str, thumb: str = "") -> "Item":
        return Item(
            id=item_id, title=c.title, domain=c.domain, subtype=c.subtype, pattern=c.pattern, scale=c.scale,
            applies_to=";".join(c.applies_to), format=c.format, file_size=size, source_name=c.source_name,
            source_url=c.source_url, author=c.author, license=c.license, license_url=c.license_url,
            attribution_text=c.attribution_text, retrieved_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            sha256=sha, notes=c.notes, path=path, thumb=thumb, preview_url=c.preview_url or "",
            file_url=c.file_url or "", link_only=c.link_only,
        )


class Manifest:
    def __init__(self, out_dir: Path):
        self.out_dir = out_dir
        self.items: list[Item] = []
        self._by_sha: dict[str, Item] = {}
        self._by_url: dict[str, Item] = {}
        p = out_dir / "manifest.json"
        if p.exists():
            for d in json.loads(p.read_text()):
                self.add(Item(**{k: d.get(k, "" if k not in ("file_size", "link_only") else (0 if k == "file_size" else False)) for k in Item.__dataclass_fields__}), save=False)

    def add(self, it: Item, save: bool = True) -> None:
        self.items.append(it)
        if it.sha256:
            self._by_sha[it.sha256] = it
        self._by_url[it.source_url] = it
        if it.file_url:
            self._by_url[it.file_url] = it

    def remove(self, it: Item) -> None:
        self.items = [x for x in self.items if x.id != it.id]
        self._by_sha.pop(it.sha256, None)
        self._by_url.pop(it.source_url, None)
        self._by_url.pop(it.file_url, None)

    def has_sha(self, sha: str) -> bool:
        return sha in self._by_sha

    def has_url(self, url: str | None) -> bool:
        return bool(url) and url in self._by_url

    def count(self, domain: str | None = None, source: str | None = None) -> int:
        return sum(1 for i in self.items if (domain is None or i.domain == domain) and (source is None or i.source_name == source))

    def next_id(self, domain: str) -> str:
        n = 1 + max([int(i.id.split("-")[-1]) for i in self.items if i.id.startswith(domain[:3].upper() + "-")] or [0])
        return f"{domain[:3].upper()}-{n:04d}"

    def save(self) -> None:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        rows = [asdict(i) for i in sorted(self.items, key=lambda i: (i.domain, i.subtype, i.id))]
        (self.out_dir / "manifest.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
        with (self.out_dir / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=MANIFEST_FIELDS, extrasaction="ignore")
            w.writeheader()
            for r in rows:
                w.writerow(r)
