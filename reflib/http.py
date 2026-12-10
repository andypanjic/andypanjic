"""Polite, cached HTTP client: one UA, <=1 req/s per host, robots.txt respected, disk cache."""
from __future__ import annotations
import hashlib
import json
import logging
import time
import urllib.robotparser as robotparser
from pathlib import Path
from urllib.parse import urlparse

import requests

log = logging.getLogger("reflib.http")


class Blocked(Exception):
    pass


class TooLarge(Exception):
    pass


class Http:
    def __init__(self, cache_dir: Path, user_agent: str, min_interval: float = 1.0, max_bytes: int = 200 * 2**20):
        self.cache = cache_dir / "http"
        self.cache.mkdir(parents=True, exist_ok=True)
        self.ua = user_agent
        self.min_interval = min_interval
        self.max_bytes = max_bytes
        self._last: dict[str, float] = {}
        self._robots: dict[str, robotparser.RobotFileParser | None] = {}
        self.s = requests.Session()
        self.s.headers["User-Agent"] = user_agent
        self.stats = {"hits": 0, "fetches": 0, "blocked": 0}

    # -- politeness -------------------------------------------------------
    def _wait(self, host: str) -> None:
        last = self._last.get(host, 0.0)
        dt = time.monotonic() - last
        if dt < self.min_interval:
            time.sleep(self.min_interval - dt)
        self._last[host] = time.monotonic()

    def _allowed(self, url: str) -> bool:
        p = urlparse(url)
        host = p.netloc
        if host not in self._robots:
            rp = robotparser.RobotFileParser()
            try:
                self._wait(host)
                r = self.s.get(f"{p.scheme}://{host}/robots.txt", timeout=20)
                if r.status_code == 200:
                    rp.parse(r.text.splitlines())
                    self._robots[host] = rp
                else:
                    self._robots[host] = None
            except requests.RequestException:
                self._robots[host] = None
        rp = self._robots[host]
        if rp is None:
            return True
        return rp.can_fetch(self.ua, url) or rp.can_fetch("*", url)

    # -- cache --------------------------------------------------------------
    def _key(self, url: str, params: dict | None) -> Path:
        h = hashlib.sha256((url + "|" + json.dumps(params or {}, sort_keys=True)).encode()).hexdigest()
        return self.cache / h[:2] / h

    def get_bytes(self, url: str, params: dict | None = None, headers: dict | None = None,
                  force: bool = False, respect_robots: bool = True) -> bytes:
        k = self._key(url, params)
        if k.exists() and not force:
            self.stats["hits"] += 1
            return k.read_bytes()
        if respect_robots and not self._allowed(url):
            self.stats["blocked"] += 1
            raise Blocked(f"robots.txt disallows {url}")
        host = urlparse(url).netloc
        self._wait(host)
        self.stats["fetches"] += 1
        with self.s.get(url, params=params, headers=headers, timeout=120, stream=True) as r:
            r.raise_for_status()
            cl = r.headers.get("Content-Length")
            if cl and int(cl) > self.max_bytes:
                raise TooLarge(f"{url} is {int(cl)/2**20:.0f} MB")
            buf = bytearray()
            for chunk in r.iter_content(1 << 16):
                buf.extend(chunk)
                if len(buf) > self.max_bytes:
                    raise TooLarge(f"{url} exceeded {self.max_bytes/2**20:.0f} MB while streaming")
        k.parent.mkdir(parents=True, exist_ok=True)
        k.write_bytes(bytes(buf))
        (k.with_suffix(".meta.json")).write_text(json.dumps({
            "url": url, "params": params, "status": r.status_code,
            "content_type": r.headers.get("Content-Type"), "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }))
        return bytes(buf)

    def get_json(self, url: str, params: dict | None = None, headers: dict | None = None, force: bool = False):
        return json.loads(self.get_bytes(url, params, headers, force).decode("utf-8"))

    def get_text(self, url: str, params: dict | None = None, headers: dict | None = None, force: bool = False) -> str:
        return self.get_bytes(url, params, headers, force).decode("utf-8", errors="replace")

    def head_size(self, url: str) -> int | None:
        """Content-Length via HEAD (None if unknown). Used to decide link-only for >200 MB files."""
        host = urlparse(url).netloc
        self._wait(host)
        try:
            r = self.s.head(url, allow_redirects=True, timeout=30)
            cl = r.headers.get("Content-Length")
            return int(cl) if cl else None
        except requests.RequestException:
            return None
