"""One module per source. Each exposes:

    SOURCE = "short-name"          # matches a key under `sources:` in config.yaml
    DOMAINS = ["construction", ...]
    def collect(ctx) -> Iterable[Candidate]

ctx is a reflib.pipeline.Context (http client, config, manifest, helpers).
"""
import importlib
import pkgutil


def discover() -> dict[str, object]:
    mods = {}
    for m in pkgutil.iter_modules(__path__):
        if m.name.startswith("_"):
            continue
        mod = importlib.import_module(f"{__name__}.{m.name}")
        if hasattr(mod, "collect") and hasattr(mod, "SOURCE"):
            mods[mod.SOURCE] = mod
    return mods
