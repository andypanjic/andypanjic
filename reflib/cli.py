"""python -m reflib collect [--source S] [--domain D] | build | rethumb | stats"""
from __future__ import annotations
import argparse
import logging
import sys
from collections import Counter
from pathlib import Path

from .config import load_config
from .http import Http
from .items import Manifest
from .pipeline import Context, ingest
from . import sources as sources_pkg
from .gallery import build_gallery
from .taxonomy import build_taxonomy, build_attribution
from . import thumbs


def cmd_collect(args) -> int:
    cfg = load_config()
    http = Http(cfg.cache_dir, cfg.user_agent, cfg.min_interval, cfg.max_file_mb * 2**20)
    man = Manifest(cfg.out_dir)
    mods = sources_pkg.discover()
    names = [args.source] if args.source else [n for n in mods if cfg.source(n)["enabled"]]
    summary = {}
    for name in names:
        mod = mods.get(name)
        if not mod:
            print(f"unknown source {name}; known: {sorted(mods)}", file=sys.stderr); return 2
        if args.domain and args.domain not in getattr(mod, "DOMAINS", []):
            continue
        ctx = Context(cfg, http, man, name)
        logging.getLogger("reflib").info("=== %s ===", name)
        try:
            for cand in mod.collect(ctx):
                if args.domain and cand.domain != args.domain:
                    continue
                ingest(ctx, cand)
                man.save()
        except Exception as e:  # noqa: BLE001
            logging.getLogger("reflib").exception("source %s failed: %s", name, e)
            ctx.report["errors"] += 1
        summary[name] = ctx.report
        man.save()
    for n, r in summary.items():
        print(f"{n:28s} +{r['added']:3d}  dup {r['dup']:3d}  lic-skip {r['skipped_license']:3d}  >200MB {r['too_large']:2d}  "
              f"link-only {r['link_only']:2d}  err {r['errors']:2d}  no-thumb {len(r['no_thumb'])}")
    print(f"http: {http.stats}")
    return cmd_build(args)


def cmd_build(args) -> int:
    cfg = load_config()
    man = Manifest(cfg.out_dir)
    items = sorted(man.items, key=lambda i: (i.domain, i.subtype, i.title.lower()))
    labels = {k: v.get("label", k) for k, v in cfg.domains.items()}
    build_gallery(items, cfg.out_dir)
    build_taxonomy(items, cfg.out_dir, labels)
    build_attribution(items, cfg.out_dir)
    man.save()
    print(f"built index.html, taxonomy.opml/md, ATTRIBUTION.md for {len(items)} items -> {cfg.out_dir}")
    return 0


def cmd_rethumb(args) -> int:
    cfg = load_config()
    man = Manifest(cfg.out_dir)
    n = 0
    for it in man.items:
        if it.thumb and not args.force:
            continue
        fp = cfg.out_dir / it.path if it.path else None
        dest = cfg.out_dir / (it.thumb or (Path(it.path).with_suffix("").as_posix() + ".thumb.png" if it.path else f"{it.domain}/{it.subtype}/{it.id}.thumb.png"))
        if thumbs.make_thumb(fp, None, dest, cfg.thumb_px):
            it.thumb = dest.relative_to(cfg.out_dir).as_posix(); n += 1
    man.save()
    print(f"re-rendered {n} thumbnails")
    return 0


def cmd_stats(args) -> int:
    cfg = load_config()
    man = Manifest(cfg.out_dir)
    for k in ("domain", "pattern", "license", "source_name", "scale"):
        print(f"\n{k}:")
        for v, n in Counter(getattr(i, k) for i in man.items).most_common():
            print(f"  {n:4d}  {v}")
    print(f"\ntotal {len(man.items)}, no thumbnail: {sum(1 for i in man.items if not i.thumb)}, link-only: {sum(1 for i in man.items if i.link_only)}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="reflib")
    p.add_argument("-v", "--verbose", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect", help="run sources (cached; reruns only fetch new items) then build outputs")
    c.add_argument("--source"); c.add_argument("--domain"); c.set_defaults(fn=cmd_collect)
    b = sub.add_parser("build", help="rebuild index.html, taxonomy, ATTRIBUTION.md from manifest.json"); b.set_defaults(fn=cmd_build)
    r = sub.add_parser("rethumb", help="render missing thumbnails"); r.add_argument("--force", action="store_true"); r.set_defaults(fn=cmd_rethumb)
    s = sub.add_parser("stats", help="counts by domain / pattern / license"); s.set_defaults(fn=cmd_stats)
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if a.verbose else logging.INFO, format="%(levelname).1s %(name)s: %(message)s")
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    return a.fn(a)
