# Design reference library collector (reflib)

A small, rerunnable Python project that curates an open-licensed visual reference library across construction, AEC/BIM, QSR,
design, computer vision, 3D/reality capture, maps, landscape architecture, diagrams, workflow patterns and people movement.

- `RECON.md`: per-domain license and access recon (read this first).
- `config.yaml`: domains, controlled vocabularies, per-source picks and caps.
- `reflib/sources/*.py`: one module per source. Each yields `Candidate`s; the pipeline downloads, hashes, dedupes, thumbnails and records them.
- `design-library/`: output (files, thumbnails, `manifest.csv/json`, `index.html`, `ATTRIBUTION.md`, `taxonomy.opml/md`, `sources.md`).
- `.cache/`: HTTP cache and shallow git clones, so reruns only fetch new items.

```bash
pip install -r requirements.txt
(cd reflib/render && npm install)          # headless renderers for .bpmn / .mmd / .drawio / map styles
cp .env.example .env                        # optional API keys
python -m reflib collect                    # all enabled sources, then build outputs
python -m reflib collect --source drawio    # one source
python -m reflib build                      # rebuild gallery/taxonomy/attribution from manifest.json
python -m reflib stats                      # counts by domain / pattern / license
```

Rules enforced in code: allowed licenses only (`reflib/items.py: license_ok`), one descriptive User-Agent, at most one request per second
per host, robots.txt respected, files over 200 MB stored as metadata + preview + link, sha256 dedupe, caps per source and per domain.
