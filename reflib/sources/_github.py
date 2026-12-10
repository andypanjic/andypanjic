"""Shallow, sparse clones of example repositories into .cache/repos (git first, HTML scraping never)."""
from __future__ import annotations
import subprocess
from pathlib import Path


def clone(cache_dir: Path, repo: str, paths: list[str] | None = None, ref: str | None = None) -> Path:
    """repo like 'jgraph/drawio'. Returns local path; reuses an existing clone (rerun-safe)."""
    dest = cache_dir / "repos" / repo.split("/")[-1]
    if dest.exists():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://github.com/{repo}.git"
    cmd = ["git", "clone", "--depth", "1", "--filter=blob:none"]
    if paths:
        cmd += ["--sparse"]
    if ref:
        cmd += ["--branch", ref]
    subprocess.run(cmd + [url, str(dest)], check=True, capture_output=True)
    if paths:
        subprocess.run(["git", "-C", str(dest), "sparse-checkout", "set", *paths], check=True, capture_output=True)
    return dest


def head_sha(dest: Path) -> str:
    return subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def blob_url(repo: str, sha: str, rel: str) -> str:
    return f"https://github.com/{repo}/blob/{sha}/{rel}"


def raw_url(repo: str, sha: str, rel: str) -> str:
    return f"https://raw.githubusercontent.com/{repo}/{sha}/{rel}"
