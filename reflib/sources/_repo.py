"""Shared logic for sources that are files inside a public git repository (shallow blobless clone, lazy blob fetch)."""
from __future__ import annotations
import fnmatch
import subprocess
from pathlib import Path

from ..items import Candidate
from . import _github as G


class Repo:
    def __init__(self, ctx, repo: str, branch: str | None = None):
        self.ctx, self.repo = ctx, repo
        self.path = G.clone(ctx.cfg.cache_dir, repo, ref=branch)
        self.sha = G.head_sha(self.path)
        self._tree: list[str] | None = None

    def files(self, pattern: str | None = None) -> list[str]:
        if self._tree is None:
            out = subprocess.run(["git", "-C", str(self.path), "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True, text=True, check=True).stdout
            self._tree = out.splitlines()
        return [p for p in self._tree if not pattern or fnmatch.fnmatch(p, pattern)]

    def exists(self, rel: str) -> bool:
        return rel in self.files()

    def read(self, rel: str) -> bytes:
        return subprocess.run(["git", "-C", str(self.path), "show", f"HEAD:{rel}"], capture_output=True, check=True).stdout

    def blob_url(self, rel: str) -> str:
        return G.blob_url(self.repo, self.sha, rel)

    def raw_url(self, rel: str) -> str:
        return G.raw_url(self.repo, self.sha, rel)

    def candidate(self, rel: str, *, title: str, domain: str, subtype: str, license: str, author: str, pattern: str,
                  scale: str, applies_to: list[str], notes: str, source_name: str, preview_rel: str | None = None,
                  fmt: str | None = None, data: bytes | None = None, license_url: str = "") -> Candidate:
        return Candidate(
            title=title, domain=domain, subtype=subtype, source_name=source_name, source_url=self.blob_url(rel),
            license=license, license_url=license_url, author=author, file_url=self.raw_url(rel),
            preview_url=self.raw_url(preview_rel) if preview_rel else None,
            format=fmt or Path(rel).suffix.lstrip(".").lower(), pattern=pattern, scale=scale, applies_to=applies_to,
            notes=notes, data=data if data is not None else self.read(rel),
        )
