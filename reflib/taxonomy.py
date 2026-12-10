"""taxonomy.opml (MindNode-importable) and taxonomy.md: domain > subtype > item."""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr


def _tree(items):
    t: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for i in items:
        t[i.domain][i.subtype].append(i)
    return t


def build_taxonomy(items, out_dir: Path, domain_labels: dict[str, str]) -> None:
    t = _tree(items)
    opml = ['<?xml version="1.0" encoding="UTF-8"?>', '<opml version="2.0"><head><title>Design reference library</title></head><body>',
            '<outline text="Design reference library">']
    md = ["# Design reference library taxonomy", ""]
    for dom in sorted(t):
        label = domain_labels.get(dom, dom)
        opml.append(f'  <outline text={quoteattr(label)} _note={quoteattr(f"{sum(len(v) for v in t[dom].values())} items")}>')
        md.append(f"- **{label}**")
        for sub in sorted(t[dom]):
            opml.append(f'    <outline text={quoteattr(sub)}>')
            md.append(f"  - {sub}")
            for it in sorted(t[dom][sub], key=lambda i: i.title.lower()):
                note = f"{it.pattern} · {it.scale} · {it.license} · {it.source_url}"
                opml.append(f'      <outline text={quoteattr(it.title)} _note={quoteattr(note)} url={quoteattr(it.source_url)}/>')
                md.append(f"    - [{it.title}]({it.source_url}) — {it.pattern}, {it.scale}, {it.license}")
            opml.append("    </outline>")
        opml.append("  </outline>")
    opml += ["</outline>", "</body></opml>"]
    (out_dir / "taxonomy.opml").write_text("\n".join(opml), encoding="utf-8")
    (out_dir / "taxonomy.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def build_attribution(items, out_dir: Path) -> None:
    by_lic: dict[str, list] = defaultdict(list)
    for i in items:
        by_lic[i.license].append(i)
    lines = ["# Attribution", "",
             "Every item in this library is used under one of the licenses below. Lines are grouped by license;",
             "each line names the work, its author, and where it came from. Keep this file with the library when you redistribute it.", ""]
    if any(i.license.startswith("ODbL") or "OpenStreetMap" in i.source_name for i in items):
        lines += ["## OpenStreetMap", "", "Map data © OpenStreetMap contributors, available under the Open Database License (ODbL): https://www.openstreetmap.org/copyright", ""]
    for lic in sorted(by_lic):
        its = by_lic[lic]
        lines += [f"## {lic} ({len(its)})", "", f"License text: {its[0].license_url}" if its[0].license_url else "", ""]
        for i in sorted(its, key=lambda x: (x.domain, x.title.lower())):
            lines.append(f"- {i.attribution_text}")
        lines.append("")
    (out_dir / "ATTRIBUTION.md").write_text("\n".join(lines), encoding="utf-8")
