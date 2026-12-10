from __future__ import annotations
import os
from dataclasses import dataclass, field
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent


def load_env(path: Path = ROOT / ".env") -> dict[str, str]:
    """Minimal .env loader (KEY=value, # comments). Values also exported to os.environ."""
    env: dict[str, str] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.split(" #", 1)[0].strip().strip('"').strip("'")
            if v:
                env[k.strip()] = v
                os.environ.setdefault(k.strip(), v)
    return env


@dataclass
class Config:
    raw: dict
    env: dict[str, str] = field(default_factory=dict)

    @property
    def out_dir(self) -> Path:
        return ROOT / self.raw["global"]["out_dir"]

    @property
    def cache_dir(self) -> Path:
        return ROOT / self.raw["global"]["cache_dir"]

    @property
    def user_agent(self) -> str:
        return self.raw["global"]["user_agent"]

    @property
    def min_interval(self) -> float:
        return float(self.raw["global"].get("min_seconds_between_requests_per_host", 1.0))

    @property
    def max_file_mb(self) -> int:
        return int(self.raw["global"].get("max_file_mb", 200))

    @property
    def thumb_px(self) -> int:
        return int(self.raw["global"].get("thumb_px", 400))

    @property
    def domains(self) -> dict:
        return self.raw["domains"]

    @property
    def sources(self) -> dict:
        return self.raw["sources"]

    def source(self, name: str) -> dict:
        s = dict(self.raw["sources"].get(name, {}))
        s.setdefault("cap", self.raw["global"].get("default_cap_per_source", 25))
        s.setdefault("enabled", True)
        return s

    def domain_cap(self, domain: str) -> int:
        return int(self.domains.get(domain, {}).get("cap", self.raw["global"].get("default_cap_per_domain", 50)))

    def key(self, env_var: str) -> str | None:
        return os.environ.get(env_var) or self.env.get(env_var)


def load_config(path: Path | None = None) -> Config:
    path = path or ROOT / "config.yaml"
    raw = yaml.safe_load(path.read_text())
    return Config(raw=raw, env=load_env())
