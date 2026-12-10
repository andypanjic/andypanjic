"""reflib: a small, rerunnable collector for an open-licensed visual reference library.

Pipeline:  sources/*.py  ->  Candidate  ->  download+hash+dedupe  ->  thumb  ->  manifest
Outputs:   design-library/<domain>/<subtype>/<slug>.<ext> (+ .thumb.png), manifest.csv/json,
           ATTRIBUTION.md, index.html, taxonomy.opml/md, sources.md
"""
__version__ = "0.1.0"
