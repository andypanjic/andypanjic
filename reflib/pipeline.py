"""Turns Candidates into Items: download (or link-only), sha256 dedupe, thumbnail, manifest row."""
from __future__ import annotations
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import Config
from .http import Http, Blocked, TooLarge
from .items import Candidate, Item, Manifest, license_ok, sha256_bytes, slugify
from . import thumbs

log = logging.getLogger("reflib.pipeline")


@dataclass
class Context:
    cfg: Config
    http: Http
    manifest: Manifest
    source: str
    report: dict = field(default_factory=lambda: {"added": 0, "dup": 0, "skipped_license": 0, "too_large": 0,
                                                  "errors": 0, "no_thumb": [], "link_only": 0})

    @property
    def out(self) -> Path:
        return self.cfg.out_dir

    def cap(self) -> int:
        return int(self.cfg.source(self.source)["cap"])

    def remaining(self, domain: str) -> int:
        """How many more items this source may add to `domain` under both caps."""
        src_left = self.cap() - self.manifest.count(source=self.source)
        dom_left = self.cfg.domain_cap(domain) - self.manifest.count(domain=domain)
        return max(0, min(src_left, dom_left))

    def seen(self, *urls: str | None) -> bool:
        return any(self.manifest.has_url(u) for u in urls if u)


def ingest(ctx: Context, c: Candidate) -> Item | None:
    rep = ctx.report
    if not license_ok(c.license):
        rep["skipped_license"] += 1
        log.info("skip (license %s): %s", c.license, c.title)
        return None
    if ctx.seen(c.file_url) if c.file_url else ctx.seen(c.source_url):
        rep["dup"] += 1
        return None
    if ctx.remaining(c.domain) <= 0:
        return None

    sub_dir = ctx.out / c.domain / slugify(c.subtype)
    slug = slugify(c.title)
    data: bytes | None = c.data
    link_only = c.link_only
    if data is None and c.file_url and not link_only:
        size = ctx.http.head_size(c.file_url)
        if size and size > ctx.cfg.max_file_mb * 2**20:
            link_only = True
            rep["too_large"] += 1
        else:
            try:
                data = ctx.http.get_bytes(c.file_url)
            except TooLarge:
                link_only = True
                rep["too_large"] += 1
            except Blocked as e:
                log.warning("%s", e); rep["errors"] += 1; return None
            except Exception as e:  # noqa: BLE001
                log.warning("download failed %s: %s", c.file_url, e); rep["errors"] += 1; return None
    if data is None and not link_only and not c.file_url:
        link_only = True

    sha = sha256_bytes(data) if data is not None else sha256_bytes((c.source_url + "|" + (c.file_url or "")).encode())
    if ctx.manifest.has_sha(sha):
        rep["dup"] += 1
        return None

    item_id = ctx.manifest.next_id(c.domain)
    rel_path = ""
    size = 0
    if data is not None:
        sub_dir.mkdir(parents=True, exist_ok=True)
        ext = (c.format or (c.file_url or "").rsplit(".", 1)[-1].split("?")[0] or "bin").lower()
        fp = sub_dir / f"{slug}.{ext}"
        n = 2
        while fp.exists() and sha256_bytes(fp.read_bytes()) != sha:
            fp = sub_dir / f"{slug}-{n}.{ext}"; n += 1
        fp.write_bytes(data)
        rel_path = fp.relative_to(ctx.out).as_posix()
        size = len(data)
        c.format = ext
    else:
        sub_dir.mkdir(parents=True, exist_ok=True)
        rep["link_only"] += 1

    # thumbnail: source preview first, else render the file
    preview = c.extra.get("preview_bytes")
    if c.preview_url and not preview and not c.preview_url.startswith("data:"):
        try:
            preview = ctx.http.get_bytes(c.preview_url)
        except Exception as e:  # noqa: BLE001
            log.info("preview fetch failed %s: %s", c.preview_url, e)
    thumb_path = sub_dir / f"{Path(rel_path).stem if rel_path else slug}.thumb.png"
    ok = thumbs.make_thumb(ctx.out / rel_path if rel_path else None, preview, thumb_path, ctx.cfg.thumb_px)
    thumb_rel = thumb_path.relative_to(ctx.out).as_posix() if ok else ""
    if not ok:
        rep["no_thumb"].append(c.title)

    if c.preview_url and c.preview_url.startswith("data:"):
        c.preview_url = ""
    it = Item.from_candidate(c, item_id, rel_path, size, sha, thumb_rel)
    it.link_only = link_only
    ctx.manifest.add(it)
    rep["added"] += 1
    log.info("+ %s [%s/%s] %s", item_id, c.domain, c.subtype, c.title)
    return it
