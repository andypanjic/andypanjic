# Recon report: open-licensed sources for the design reference library

Date: 2026-12-10. Nothing has been downloaded beyond license files, API index pages, and three shallow git clones used to count files. Verdicts: **USE** / **USE (thin)** / **CHECK** (promising, not yet verifiable) / **SKIP**.

Allowed licenses: PD/CC0, US federal works, CC BY, CC BY-SA, MIT, Apache-2.0, BSD, ODbL, GPL/LGPL example files. NC/ND and unclear licenses are excluded.

## Environment notes that shaped this recon

- The session started with a 20-host allowlist; it is now unrestricted. A few sites still refuse automated clients at their edge: `www.osha.gov` and `highways.dot.gov` answer 403 to any non-browser client, `pubs.etic.nps.gov` drops the connection. These are site-side, not policy; they are marked CHECK.
- GitHub REST calls for repositories other than this one are refused in this session. Public repos clone fine with `git clone --depth 1 --filter=blob:none`, so every GitHub source uses git, which is what you asked for anyway.
- Wikimedia Commons throttles this egress IP hard (HTTP 429 after a handful of calls, `retry-after` about 30 s). The collector will back off and stay serial; expect Commons to be slow rather than impossible. An OAuth client would lift the limit; that is optional.
- Overpass (`overpass-api.de`) reset every TCP connection from here during recon. Its usage policy also discourages anything beyond one-off queries. Plan: a handful of small bbox queries, cached; fallback to Overture Maps buildings (ODbL) read from S3.

## 1. Construction

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| FHWA MUTCD 2009, Chapter 6H typical applications | US federal work | Per-figure GIF, `mutcd.fhwa.dot.gov/htm/2009/images/fig6h_NN.gif` + long-description HTML per figure | 46 TA diagrams (590×1107 px) | https://mutcd.fhwa.dot.gov/htm/2009/part6/part6h.htm · https://mutcd.fhwa.dot.gov/htm/2009/images/fig6h_01.gif · https://mutcd.fhwa.dot.gov/htm/2009/part6/fig6h_01_longdesc.htm | No | **USE**: the canonical work-zone layouts, one file per figure, captions free |
| FHWA MUTCD 11th ed. Part 6 (2023) | US federal work | Single PDF (4.4 MB, 204 pp); figures cropped with PyMuPDF | ~46 TA figures in Chapter 6P | https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part6.pdf · https://mutcd.fhwa.dot.gov/kno_11th_Edition.htm · https://mutcd.fhwa.dot.gov/kno_11th_Editionr1.htm | No | **USE** for a few current-edition figures; cite "MUTCD 11th Ed. Fig. 6P-n" |
| OSHA publications and eTools | PD per OSHA pubs ("in the public domain… source credit requested") | PDF; site returns 403 to non-browser clients | dozens of construction pubs with line art (scaffolds, trenching, fall protection) | https://www.osha.gov/sites/default/files/publications/osha3150.pdf · https://www.osha.gov/etools/scaffolding · https://www.osha.gov/etools | No | **CHECK**: blocked at the edge for automated clients; skip eTool photos (stock) |
| HAER drawings, Library of Congress | PD (NPS: "Materials created for HABS, HAER, or HALS are in the public domain") | LoC JSON API, no key, 20 req/min; sheets as 640/1024 px JPEG on tile.loc.gov | 10,619 HAER items online, ~7,400 drawing sheets; mostly as-built engineering, few erection sequences | https://www.loc.gov/item/dc0626/?fo=json · https://tile.loc.gov/storage-services/service/pnp/habshaer/dc/dc0600/dc0626/sheet/00001r.jpg · https://www.loc.gov/collections/historic-american-buildings-landscapes-and-engineering-records/?fa=contributor:historic+american+engineering+record&fo=json | No | **USE** for structural details and erection-sequence sheets (search `erection sequence`) |
| Wikimedia Commons: Gantt charts, CPM | Per-file (filter CC0/PD/BY/BY-SA) | MediaWiki API | Category:Gantt_charts 98 files; no categories exist for site logistics, phasing or TCPs | https://commons.wikimedia.org/wiki/Category:Gantt_charts · https://commons.wikimedia.org/wiki/File:2017-03-14-Gantt.png · https://commons.wikimedia.org/wiki/File:01.11.2006_Projektplan.png | No | **USE (thin)**: schedules only |
| FHWA Federal Lands standard drawings, work-zone appendices | US federal work | PDF; site returns 403 to non-browser clients | unknown | https://highways.dot.gov/federal-lands/std-drawings/E635-12.pdf · https://highways.dot.gov/safety/local-rural/maintenance-signs-and-sign-supports/appendix-c-three-typical-work-zone-layouts | No | **CHECK** |

**Thin: yes.** Work-zone layouts are well covered. Site logistics plans, phasing diagrams and real construction schedules are contractor deliverables and essentially do not exist under open licenses. Gap ideas: compose logistics/phasing plans on HABS/HAER site plans using MUTCD symbology; GAO/USACE audit reports contain PD schedule figures; state DOT standard TCP sheets only where a state publishes explicit open terms.

## 2. AEC / BIM

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| HABS drawings, Library of Congress | PD (NPS statement + LoC "no known restrictions") | LoC JSON API (`fa=contributor:historic+american+buildings+survey`), 1024 px JPEG per sheet; TIFF masters up to 700 MB (link only) | 34,191 HABS items online, ~64,000 measured-drawing sheets: plans, sections, elevations, details | https://www.loc.gov/item/ca4441/?fo=json · https://tile.loc.gov/storage-services/service/pnp/habshaer/ca/ca4400/ca4441/sheet/00001v.jpg · https://www.loc.gov/collections/historic-american-buildings-landscapes-and-engineering-records/?fa=contributor:historic+american+buildings+survey&fo=json | No | **USE**: best 2D source in the whole library |
| buildingSMART/Sample-Test-Files | CC BY 4.0 (LICENSE file) | git clone (done, 35 .ifc, largest 2.3 MB) | 35 IFC files across IFC2x3 / IFC4 / IFC4.3: architecture, structural, HVAC, plumbing, bridge, landscaping scenes | https://github.com/buildingSMART/Sample-Test-Files · …/blob/master/LICENSE · "IFC 4.0.2.1 (IFC 4 ADD2 TC1)/Simple-Scene/Building-Architecture.ifc" | No | **USE**: the only clean-licensed IFC set; render plans/axons ourselves with IfcOpenShell |
| buildingsmart-community/Community-Sample-Test-Files | CC BY 4.0 asserted in README only; Git LFS | git clone + lfs | larger community models (Duplex, Schependomlaan etc.) | https://github.com/buildingsmart-community/Community-Sample-Test-Files | No | **USE with per-folder check** |
| IfcOpenShell test inputs | LGPL-3.0 | git clone | dozens of small test IFCs | https://github.com/IfcOpenShell/IfcOpenShell | No | **USE (low priority)** |
| Wikimedia Commons: Floor plans, Architectural sections, Architectural drawings | Per-file | MediaWiki API, recurse subcategories | 646 + 196 + 1,522 files (plus 18/20/26 subcats) | https://commons.wikimedia.org/wiki/Category:Floor_plans · https://commons.wikimedia.org/wiki/Category:Architectural_sections · https://commons.wikimedia.org/wiki/Category:Architectural_drawings | No | **USE** |
| GSA BIM Guides | US federal work | PDF; all live URLs 404, archive copies only | 8 guides | https://www.gsa.gov/website-information/website-policies | No | **SKIP** for now (dead links, text-heavy) |
| Open IFC Model Repository (Auckland) | unverified; SPA with login | HTML | ~130 models | https://openifcmodel.cs.auckland.ac.nz/ | maybe | **SKIP** |
| buildingSMART IFC4.3.x-sample-models | CC BY-ND 4.0 | git | — | https://github.com/buildingSMART/IFC4.3.x-sample-models | No | **SKIP** (ND) |
| IfcOpenShell/files, ThatOpen samples, Speckle samples, Ladybug (AGPL), NIBS (ND) | unclear / ND / AGPL | — | — | — | — | **SKIP** |

**Thin: no for 2D, yes for IFC and coordination views.** Only buildingSMART IFCs are clearly licensed. No open clash/coordination views exist; the plan is to render them from the CC BY IFCs (plan cut, axonometric, discipline overlays, ifcclash output).

## 7. Maps

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| Natural Earth | Public domain (terms-of-use page) | Direct zips on naciscdn.org (naturalearthdata.com download links return 500) | ~150 vector themes × 3 scales | https://naciscdn.org/naturalearth/110m/cultural/ne_110m_admin_0_countries.zip · https://naciscdn.org/naturalearth/110m/physical/ne_110m_land.zip · https://www.naturalearthdata.com/about/terms-of-use/ | No | **USE** |
| USGS National Map (TNM Access API) | US federal work | JSON API, anonymous; `previewGraphicURL` thumbnails per product | 65,240 US Topo GeoPDFs (33-42 MB each: link only) + historical topos | https://tnmaccess.nationalmap.gov/api/v1/products?datasets=US%20Topo%20Current&max=3&outputFormat=JSON · https://tnmaccess.nationalmap.gov/api/v1/datasets? · https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/USTopo/PDF/TX/TX_7_L_Ranch_20220607_TM_tn.jpg | No | **USE** (thumbnails + metadata + links) |
| FAA airport diagrams (d-TPP) | US federal work | Directory index + per-PDF; cycle metafile XML, `chart_code=APD` | 959 airport diagrams per cycle (~300 KB PDFs) | https://aeronav.faa.gov/d-tpp/ · https://aeronav.faa.gov/d-tpp/2612/00375AD.PDF · https://aeronav.faa.gov/d-tpp/2612/xml_data/d-tpp_Metafile.xml | No | **USE**: excellent site-plan proxies |
| OpenStreetMap / Overpass | ODbL 1.0 | Overpass QL (one-off only per policy; TCP resets from here) | unbounded | https://www.openstreetmap.org/copyright · https://overpass-api.de/api/interpreter · https://wiki.openstreetmap.org/wiki/Overpass_API | No | **USE** sparingly; fallback Overture |
| Overture Maps | buildings/transport ODbL; places CDLA-Permissive 2.0 | Anonymous S3 GeoParquet (DuckDB bbox pushdown) | 6 themes per release | https://docs.overturemaps.org/attribution/ · https://overturemaps-us-west-2.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/ · s3://overturemaps-us-west-2/release/2026-11-18.0/theme=buildings/ | No | **USE** for campus/site footprints |
| MapLibre GL JS + demotiles | BSD-3-Clause | git; style.json | 142 example pages; 1 demo style | https://demotiles.maplibre.org/style.json · https://github.com/maplibre/maplibre-gl-js/tree/main/test/examples · https://github.com/maplibre/demotiles | No | **USE** (render with Playwright) |
| OpenFreeMap + OpenMapTiles styles (Bright, Positron, Liberty) | MIT project; style design CC BY 4.0, code BSD-3 | Keyless tiles `tiles.openfreemap.org/styles/{liberty,bright,positron}` | 3 styles | https://openfreemap.org/ · https://github.com/hyperknot/openfreemap-styles/blob/main/LICENSE.md · https://raw.githubusercontent.com/openmaptiles/osm-bright-gl-style/master/style.json | No | **USE**: keyless backend for style thumbnails |
| Protomaps basemaps | Design CC0, code BSD-3 | git / npm `@protomaps/basemaps` | 5 flavors | https://github.com/protomaps/basemaps/blob/main/LICENSE.md · https://raw.githubusercontent.com/protomaps/basemaps/main/sprites/flavors/light.json · https://maps.protomaps.com/ | Key for hosted tiles only | **USE** |
| CARTO basemap-styles | BSD-3 (styles); tile service enterprise-only | git | positron, dark-matter, voyager | https://github.com/CartoDB/basemap-styles · https://raw.githubusercontent.com/CartoDB/basemap-styles/master/mapboxgl/positron.json | No | **USE** with OpenFreeMap tiles |
| OSM Carto, HOT Humanitarian style | CC0 | git (CartoCSS) | 2 styles | https://github.com/gravitystorm/openstreetmap-carto · https://github.com/hotosm/HDM-CartoCSS | No | **USE** as metadata + one screenshot (needs Mapnik stack) |
| Stamen Toner / Watercolor via Stadia | Tiles CC BY 4.0; GL stylesheets CC BY-NC-SA (skip those) | Hosted tiles | 3 styles | https://maps.stamen.com/stadia-partnership/ · https://docs.stadiamaps.com/attribution/ | Yes (free tier) | **USE tiles only if you add a key**; otherwise metadata |
| deck.gl + deck.gl-data | MIT; data per folder (CC BY 4.0 / PD) | git; ready thumbnails `images/layers/demo-thumb-*.jpg` | 41 website examples, 68 data files | https://github.com/visgl/deck.gl-data · https://raw.githubusercontent.com/visgl/deck.gl-data/master/images/layers/demo-thumb-arc.jpg · https://raw.githubusercontent.com/visgl/deck.gl-data/master/website/bart-stations.json | No | **USE** |
| kepler.gl + kepler.gl-data | MIT / Apache 2.0; Uber Movement dataset CC BY-NC (exclude) | git | ~15 sample datasets | https://github.com/keplergl/kepler.gl-data · https://raw.githubusercontent.com/keplergl/kepler.gl-data/master/README.md | No | **USE** (drop movement_pittsburgh) |
| US Census TIGER/Line | US federal work | Direct zips | thousands | https://www2.census.gov/geo/tiger/TIGER2024/STATE/tl_2024_us_state.zip | No | **USE** for portfolio-map bases |
| NPS maps + symbol library | PD (NPS); symbols BSD | HTML; git | 2,611 SVG symbols; park maps behind a JS finder | https://www.nps.gov/carto/ · https://www.nps.gov/subjects/gisandmapping/upload/map_patterns.zip · https://github.com/nationalparkservice/symbol-library | No | **USE** symbols/patterns; park maps CHECK |
| Wikimedia Commons: Campus maps, Site plans | Per-file (samples CC BY-SA 4.0) | MediaWiki API | counts unobtained (429) | https://commons.wikimedia.org/wiki/Category:Campus_maps · https://commons.wikimedia.org/wiki/Category:Site_plans | No | **USE** |
| Esri Open Data, NYC Open Data | per-dataset / NYC terms (403 to our UA) | — | — | — | — | **SKIP** |

**Thin: only for campus and portfolio maps.** Basemap styles and thematic data are abundant. Campus/site maps will mostly be rendered by us from Overture/OSM footprints with CC0 Protomaps styling; FAA airport diagrams stand in as drawn site plans.

## 9. Diagrams

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| draw.io templates (jgraph/drawio, branch dev) | Apache 2.0 | git; `src/main/webapp/templates/` ships .xml + matching .png and .svg | 156 templates: cloud 41, business 15, network 13, software 12, flowcharts 9, uml 8, charts 6, … | https://github.com/jgraph/drawio/tree/dev/src/main/webapp/templates · …/templates/business/bpmn.xml · …/templates/business/bpmn.png | No | **USE**: editable, previews included |
| Excalidraw libraries | MIT | git; `libraries.json` index with preview per library | 232 .excalidrawlib, all with PNG/JPG previews | https://github.com/excalidraw/excalidraw-libraries · …/libraries/7demonsrising/azure-compute.excalidrawlib · libraries.json | No | **USE** |
| Mermaid docs (branch develop) | MIT | git; fenced ```mermaid blocks in `packages/docs/syntax/*.md` | 556 examples: flowchart 116, sequence 38, class 38, block 30, ER 25, state 22, mindmap 15, swimlanes 13, gantt 11, architecture 6, C4 6 | https://github.com/mermaid-js/mermaid/tree/develop/packages/docs/syntax · …/syntax/swimlanes.md · …/syntax/architecture.md | No | **USE** (rendered headlessly) |
| Open Practice Library | Content CC BY 4.0 (footer); code Apache 2.0 | git `src/pages/practice/*.md` + `static/images/` | 267 practices, a few dozen diagrams | https://openpracticelibrary.com/practice/service-blueprint/ · https://openpracticelibrary.com/practice/rapid-value-stream-mapping/ · https://github.com/openpracticelibrary/openpracticelibrary | No | **USE** |
| C4 model | CC BY 4.0 (site footer: "example diagrams are licensed under CC BY 4.0") | HTML + PNG | ~10-15 example diagrams | https://c4model.com/diagrams · https://c4model.com/images/examples/Containers.png | No | **USE** |
| Team Topologies shape templates | CC BY-SA 4.0 | git | 1 drawio, 1 excalidrawlib, 16 PNG | https://github.com/TeamTopologies/Team-Shape-Templates · …/diagrams.net/TeamTopologies.xml | No | **USE** (org-structure shapes) |
| Kubernetes docs | CC BY 4.0 | git `static/images/docs/` | ~65 architecture SVG/PNG | https://github.com/kubernetes/website · …/static/images/docs/components-of-kubernetes.svg | No | **USE** (system architecture) |
| Temporal docs | MIT | git `static/diagrams/` | 96 SVG/PNG | https://github.com/temporalio/documentation/tree/main/static/diagrams | No | **USE** |
| Google Cloud Architecture Center | CC BY 4.0 (page footer, "except as otherwise noted") | HTML; images JS-injected (Playwright) | hundreds of pages | https://docs.cloud.google.com/architecture/hybrid-multicloud-patterns-and-practices | No | **USE** a handful (hub-and-spoke, landing zones) |
| US federal org charts (GSA etc.) | US federal work | HTML + image, per agency | dozens | https://www.gsa.gov/about-us/organization · https://www.gsa.gov/system/files/GSA_org_chart_021926_900px_1.jpg | No | **USE** (small curated set) |
| NIST SP 800 / GAO / DoDAF figures | US federal work | PDF | n/a | — | No | **CHECK** (manual figure extraction) |
| Wikimedia Commons: Organization charts, RACI, Hub-and-spoke | Per-file | API (throttled) | unverified; some category names empty | https://commons.wikimedia.org/wiki/Category:Organizational_charts | No | **USE** with filter |
| Azure Architecture Center, AWS icons, CNCF logos, Structurizr, PlantUML examples, servicedesigntools.org (CC BY-NC-ND) | unverified / proprietary / NC-ND | — | — | — | — | **SKIP** |

**Thin: yes for governance tiers, RACI and hub-and-spoke as found images.** System architecture is abundant. Gap ideas: build governance/RACI/hub-spoke references ourselves as editable Mermaid (`block-beta`) and draw.io XML variants under Apache 2.0; curate US federal org charts; Team Topologies shapes.

## 10. Workflow patterns

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| OMG BPMN MIWG test suite | CC BY 3.0 (README) | git; `Reference/*.bpmn` with matching `.png` | 22 reference models (A.1.0 … C.10.0) + 27 PNG; 1,010 vendor round-trips | https://github.com/bpmn-miwg/bpmn-miwg-test-suite · …/Reference/A.1.0.bpmn · …/Reference/A.1.0.png | No | **USE**: canonical BPMN with reference renders |
| Camunda examples (camunda/camunda-bpm-examples) | Apache 2.0 | git | 54 .bpmn, 45 PNG | https://github.com/camunda/camunda-bpm-examples · …/clients/java/order-handling/order-handling.bpmn | No | **USE** |
| bpmn-io/bpmn-js-examples | MIT (README) | git | 26 .bpmn (pizza collaboration variants) | https://github.com/bpmn-io/bpmn-js-examples · …/colors/resources/pizza-collaboration.bpmn | No | **USE** |
| Flowable engine | Apache 2.0 | git | 3,072 .bpmn20.xml test fixtures (few with layout) | https://github.com/flowable/flowable-engine | No | **USE** secondary (pick ones with DI) |
| Mermaid: flowchart, sequence, journey, gantt, swimlanes | MIT | git | 116 + 38 + 1 + 11 + 13 | https://github.com/mermaid-js/mermaid/blob/develop/packages/docs/syntax/swimlanes.md | No | **USE** |
| 18F Methods | CC0 1.0 + US PD | HTML, SVG | ~5 (service blueprint, journey map, system map) | https://guides.18f.org/methods/decide/service-blueprint/ · https://guides.18f.org/methods/service-blueprint-example/ · https://guides.18f.org/img/9i2J0gVcfG-1462.svg | No | **USE** |
| Open Practice Library: service blueprint, VSM, event storming | CC BY 4.0 | git / HTML | 3-5 images | https://openpracticelibrary.com/practice/service-blueprint/ | No | **USE (thin)** |
| draw.io business/flowchart templates | Apache 2.0 | git | 9 flowcharts + BPMN + swimlane templates | see Diagrams | No | **USE** |
| Argo Workflows, Airflow, Temporal docs | Apache 2.0 / MIT | git | DAG and architecture images | https://github.com/argoproj/argo-workflows | No | **USE** secondary |
| Wikimedia Commons: Swimlane diagrams, Value stream maps, BPMN | Per-file | API | non-empty, counts unobtained | https://commons.wikimedia.org/wiki/Category:Swimlane_diagrams | No | **USE** with filter |
| workflowpatterns.com | unverified (TLS broken, no license) | — | — | — | — | **SKIP** |
| servicedesigntools.org, NN/g, Lean Enterprise Institute | NC-ND / copyright | — | — | — | — | **SKIP** |

**Thin: yes for service blueprints and value stream maps.** BPMN is rich. Gap ideas: 18F + OPL + hand-built Mermaid/draw.io blueprints and VSMs (editable, Apache 2.0).

## 8. Landscape architecture

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| HALS drawings, Library of Congress | PD (NPS statement + LoC advisory) | LoC JSON API (`fa=contributor:historic+american+landscapes+survey\|online-format:image`); parse `medium` for "Measured Drawing(s): N" to skip photo-only surveys | 1,047 HALS items, 523 with images, ~1,450 drawing sheets (site plans, planting plans, grading) | https://www.loc.gov/item/ca4441/?fo=json (43 sheets) · https://tile.loc.gov/storage-services/service/pnp/habshaer/ca/ca4400/ca4441/sheet/00001v.jpg · https://www.loc.gov/item/ak0532/?fo=json (photos only; negative example) | No | **USE**: the only sizeable PD set of drawn landscape plans |
| HABS site plans | PD | same API; sheet 1 of most HABS sets is a site plan | thousands | https://www.loc.gov/collections/historic-american-buildings-landscapes-and-engineering-records/?fa=contributor:historic+american+buildings+survey&q=site+plan&fo=json | No | **USE** |
| NPS Cultural Landscape Reports (IRMA DataStore) | PD for NPS-drawn figures; third-party maps excepted | PDF via `irma.nps.gov/DataStore/DownloadFile/<id>` | hundreds of CLRs with existing-conditions and period plans | https://www.nps.gov/subjects/culturallandscapes/planning.htm · https://www.nps.gov/orgs/1594/oclp-publications.htm · https://irma.nps.gov/DataStore/DownloadFile/501621 | No | **USE** (per-figure credit check) |
| NPS Denver Service Center eTIC | PD (NPS works) | Web app; connection dropped from this environment | 50,000+ planning/design/construction drawings | https://www.nps.gov/orgs/1804/dsctic.htm · https://pubs.etic.nps.gov/ | unknown | **CHECK**: potentially the best landscape source |
| Wikimedia Commons: Garden plans, Site plans (+ subcats) | Per-file (historic plans mostly PD-old) | MediaWiki API | 157 + 7 files directly, volume in 13 + 15 subcats; Park_maps empty | https://commons.wikimedia.org/wiki/Category:Garden_plans · https://commons.wikimedia.org/wiki/Category:Site_plans | No | **USE** |
| Olmsted Associates records, LoC | PD by age / no known restrictions | LoC API | 1,295 digital files, mostly correspondence; few plans | https://www.loc.gov/collections/olmsted-associates-records/about-this-collection/ | No | **USE (low yield)** |
| NPS Olmsted Archives on Flickr | Flickr license code 0 = All Rights Reserved; NPS asks for permission | Flickr API | 220,518 images, ~140k plans | https://www.flickr.com/photos/olmsted_archives/ · https://www.nps.gov/frla/olmstedarchives.htm | Yes | **SKIP** (rights asserted; worth a rights inquiry, biggest potential win) |
| USDA NRCS standard drawings (planting, erosion details) | US federal work | PDF per state | dozens per state | https://www.nrcs.usda.gov/state-offices/pennsylvania/standard-pennsylvania-drawings | No | **CHECK** |
| USACE engineer manuals (levee planting) | US federal work | PDF | few | https://www.publications.usace.army.mil | No | **CHECK (low yield)** |
| Dumbarton Oaks garden archives, municipal planning sites | no open license | — | — | — | — | **SKIP** |

**Thin: moderately.** Clearly-PD drawn plans are roughly 1,450 HALS sheets plus a few hundred Commons garden plans and CLR figures. Modern grading and planting plans by practicing firms are absent. The two largest pools (Olmsted Flickr, NPS eTIC) are blocked by a rights assertion and by connectivity respectively. Gap ideas: probe eTIC from a browser or ask for its export API; mine CLRs through IRMA; filter HABS sheets whose caption contains "Site Plan"; a rights inquiry to the Olmsted Archives.

## 5. Computer vision

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| Hugging Face Hub datasets + datasets-server | Per-dataset license tag (filter `license:cc-by-4.0`, `cc0-1.0`, `cc-by-sa-4.0`, `mit`, `apache-2.0`); check README too | REST JSON, anonymous; per-row preview images via `/rows` (signed URLs that expire; download immediately) | Hundreds of CC BY seg/det sets. Shortlist: Voxel51/dacl10k (bridge damage seg), keremberke/satellite-building-segmentation, hotosm/vhr-building-segmentation, LibreYOLO/construction-safety-gsnvb, athkot/construction-ppe-synthetic-10k, rsi/PixelsPointsPolygons, Voxel51/FloorPlanCAD (CC BY-SA), zimhe/manual-floor-plan-1k (MIT) | https://huggingface.co/api/datasets?filter=license:cc-by-4.0,task_categories:image-segmentation&limit=50 · https://huggingface.co/api/datasets/Voxel51/dacl10k · https://datasets-server.huggingface.co/rows?dataset=keremberke/satellite-building-segmentation&config=full&split=train&offset=0&length=2 | No for public sets (token only for gated, which we skip) | **USE**: best single CV feed; overlays drawn by us from the annotations |
| Open Images V7 | Annotations CC BY 4.0; images CC BY 2.0 per-image (License column in CSV) | Direct CSVs on GCS + per-image JPEG on S3; mask zips ~3.7 MB each | 41k validation images; seg masks for a subset | https://storage.googleapis.com/openimages/2018_04/validation/validation-images-with-rotation.csv · https://storage.googleapis.com/openimages/v5/validation-annotations-object-segmentation.csv · https://open-images-dataset.s3.amazonaws.com/validation/0001eeaf4aed83f9.jpg | No | **USE**: pick ~10 building/vehicle/person images, overlay official masks |
| COCO 2017 | Annotations CC BY 4.0; images Flickr per-image, keep license ids 4 (BY), 5 (BY-SA), 7 (no known restrictions), 8 (US Gov) | S3 path-style URLs (vhost cert mismatch); annotations zip 253 MB = link only, stream instances_val2017.json | ~1/3 of 123k images pass the filter | https://s3.amazonaws.com/images.cocodataset.org/annotations/annotations_trainval2017.zip · https://s3.amazonaws.com/images.cocodataset.org/val2017/000000039769.jpg · https://cocodataset.org/#termsofuse | No | **USE (filtered)** |
| Open3D sample data | Code MIT; demo cloud data licenses unstated (Bunny = Stanford, non-commercial) | pip / GitHub releases | 43 datasets | https://github.com/isl-org/open3d_downloads/releases/download/20220201-data/DemoICPPointClouds.zip | No | **USE Open3D as renderer only**; feed it USGS/Poly Haven/NASA data |
| CVAT docs, Label Studio docs | MIT / Apache 2.0 | git | dozens of annotation-UI screenshots | https://github.com/cvat-ai/cvat/tree/develop/site · https://github.com/HumanSignal/label-studio | No | **USE** (annotation styles) |
| LVIS | CC BY 4.0 annotations over COCO images | JSON (~1 GB, link only) | 1,203 categories | https://www.lvisdataset.org/ | No | **USE (link + a few rendered overlays)** |
| Roboflow Universe | per-dataset CC BY 4.0 common | API key + account | many construction sets | https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety | Yes | **SKIP** (key + sign-up); HF mirrors of the same exports cover it |
| Semantic3D, Paris-Lille-3D, Toronto-3D, S3DIS, Cityscapes, ADE20K, CubiCasa5k, CVC-FP, ROBIN, Rent3D, SODA, MOCS, ACID, Ultralytics (AGPL), Stanford scans (non-commercial), Detectron2 demo photos | NC / unclear / form / AGPL | — | — | — | — | **SKIP** |

**Thin: yes for deviation heatmaps and registration visuals, no for overlays.** No openly licensed set of scan-vs-design deviation renders exists anywhere. Plan: render them ourselves with Open3D (MIT) from USGS lidar tiles and Poly Haven/NASA meshes (perturb, ICP, colour by distance), which yields CC0-licensable originals.

## 6. 3D modeling / reality capture

| Source | License (verified) | Access | Est. relevant items | Typical size | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|---|
| Poly Haven | CC0 (API README, ToS) | REST JSON: `/assets?t=models`, `/files/{id}`, CDN thumbs | 522 models (+ textures, HDRIs) | glTF 1k ≈ 0.8 MB, 4k ≈ 11 MB | https://api.polyhaven.com/assets?t=models · https://api.polyhaven.com/files/ArmChair_01 · https://cdn.polyhaven.com/asset_img/thumbs/ArmChair_01.png?width=256&height=256 | No | **USE**: cleanest 3D source (furniture, fixtures, props for interiors) |
| Khronos glTF-Sample-Assets | Per-model SPDX in metadata.json: 62 CC0, 46 CC BY 4.0, ~30 CC0/BY with trademark marks; 8 excluded | raw URLs + `model-index.json`; screenshot per model | ~140 usable | 0.1-30 MB | https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/model-index.json · …/Models/ABeautifulGame/metadata.json · …/Models/GlassHurricaneCandleHolder/glTF-Binary/GlassHurricaneCandleHolder.glb | No | **USE** |
| NASA 3D Resources | US Government work ("free and without copyright") | git index + raw URLs; PNG preview per model | 227 model folders, 257 GLB, 342 STL | 1-100 MB | https://github.com/nasa/NASA-3D-Resources · …/3D%20Models/70-meter%20Dish/70%20meter%20dish.glb · …/70%20meter%20dish.png | No | **USE** (structures, dishes, facilities) |
| USGS 3DEP lidar | US Government public domain | S3 EPT (`usgs-lidar-public`, 2,304 projects, 0.5 MB LAZ nodes) or TNM API (`Lidar Point Cloud (LPC)`, 74 MB tiles with browse JPG) | millions of tiles | 0.5 MB nodes; 74 MB tiles | https://usgs-lidar-public.s3.amazonaws.com/USGS_LPC_CO_SoPlatteRiver_Lot5_2013_LAS_2015/ept.json · …/ept-data/1-0-0-0.laz · https://tnmaccess.nationalmap.gov/api/v1/products?datasets=Lidar%20Point%20Cloud%20(LPC)&bbox=-105.01,39.74,-104.99,39.76&prodFormats=LAZ&max=3&outputFormat=JSON | No | **USE**: raw material for point clouds, registration and deviation renders |
| Smithsonian Open Access 3D | CC0 subset | api.si.edu needs api.data.gov key; 3d.si.edu blocks bots; CC0 metadata dumps on S3 need no key | ~2,000 models | 10-200 MB | https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/index.txt · https://api.si.edu/openaccess/api/v1.0/search?q=3d&rows=1 · https://3d.si.edu | **Yes** (SMITHSONIAN_API_KEY) | **USE metadata + links**; GLB downloads once you add a key |
| Sketchfab | Per-model; `/v3/search?downloadable=true&license=cc0` works anonymously; download needs a token | REST JSON | thousands of CC0 / CC BY downloadable | 0.3-115 MB | https://api.sketchfab.com/v3/search?type=models&downloadable=true&license=cc0&count=3 · https://api.sketchfab.com/v3/licenses · https://api.sketchfab.com/v3/models/{uid}/download | Search no; **download yes** (SKETCHFAB_TOKEN) | **USE metadata + thumbnails + links**; files once you add a token |
| Amazon Berkeley Objects | CC BY 4.0 (README) | S3; 150 GB tar (link only); per-item glTF a few MB | 7,953 glTF models | few MB each | https://amazon-berkeley-objects.s3.amazonaws.com/README.md · https://amazon-berkeley-objects.s3.amazonaws.com/index.html | No | **USE** a few furniture items |
| Objaverse 1.0 | ODC-By dataset; per-object Sketchfab CC (721K CC BY, 16K CC BY-SA; exclude NC) | HF repo + `objaverse` package | 737K usable | 1-50 MB | https://huggingface.co/datasets/allenai/objaverse | No | **USE (filtered)**, low priority given Poly Haven |
| Thingi10K | per-thing license field | pip `thingi10k` | subset CC | KB-MB | https://github.com/Thingi10K/Thingi10K | No | **USE (filtered)**, low priority |
| three.js example models | MIT code; per-model credits only in example HTML | raw | ~30 | 1-40 MB | https://github.com/mrdoob/three.js/tree/dev/examples/models | No | **CONDITIONAL**: only models with explicit CC credit |
| Gaussian splat samples (Inria, antimatter15 demo scenes, nerfstudio data, gsplat examples), Mip-NeRF 360, Tanks and Temples | NC / unlicensed / contradictory | — | — | — | — | — | **SKIP**; train our own splats from CC0 renders if wanted |
| ScanNet, Matterport3D, Replica, HM3D, CyArk/Open Heritage 3D (default NC), Scottish Ten, Blender demo files (403), LoC 3D (unverified) | NC / form / unverified | — | — | — | — | — | **SKIP** |
| OpenTopography | open for commercial use with attribution; key required | REST | thousands | GB | https://opentopography.org/usageterms | Yes | **SKIP**: USGS S3 covers the same data without a key |

**Thin: only Gaussian splats.** Meshes, photogrammetry and point clouds are plentiful. Gap ideas: train a splat with gsplat (Apache 2.0) from Poly Haven turntable renders; USGS browse JPGs give instant point-cloud previews; Open3D renders for registration and heatmaps.

## 3. QSR

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| USPTO patent drawings | Not subject to copyright except 37 CFR 1.71(d) notices (uspto.gov terms of use); check first page per PDF | Direct PDF: `image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/{number}`; search via PatentsView API (key, 45 req/min) or a hand-picked list; Google Patents is bot-blocked | hundreds in drive-in / queuing classes (CPC A47F 10/06, G06Q 50/12) | https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7895797 (drive-thru with delayed-order parking + bypass lane) · …/downloadPdf/11776076 (parallel queuing spaces feeding one lane) · …/downloadPdf/20040035643 (drive-through capacity/queuing) | No for PDFs; PatentsView search needs a free key | **USE**: the only open source of drawn drive-thru and queue layouts; figure pages cropped with PyMuPDF |
| OpenStreetMap via Overpass | ODbL 1.0; public instance policy ~10k req/day | `POST overpass-api.de/api/interpreter`; connection reset from this sandbox on every attempt (test from your network) | unbounded footprints with `amenity=fast_food` + `drive_through=yes` | https://dev.overpass-api.de/overpass-doc/en/preface/commons.html · https://overpass-api.de/api/interpreter · https://www.openstreetmap.org/copyright | No | **USE**: render footprints + service roads into schematic site plans; Overture buildings as fallback |
| Wikimedia Commons | Per-file | MediaWiki API | Drive-throughs 29 files + 12 subcats; Interiors_of_fast_food_restaurants 78; Restaurant_kitchens 78; no restaurant floor-plan category exists | https://commons.wikimedia.org/wiki/Category:Drive-throughs · https://commons.wikimedia.org/wiki/Category:Interiors_of_fast_food_restaurants · https://commons.wikimedia.org/wiki/Category:Restaurant_kitchens | No | **USE** (photos of built conditions) |
| Openverse | Per-result; `license_type=commercial,modification` excludes NC/ND | REST, anonymous (100/min burst, 1000/day per IP, 240 results cap) | drive-through 240, fast food interior 64, queue 240 | https://api.openverse.org/v1/images/?q=drive-through&license_type=commercial,modification · https://www.flickr.com/photos/38511994@N07/49732775112 (CC BY-SA 2.0) · https://commons.wikimedia.org/w/index.php?curid=196271787 (CC BY) | No (OAuth app optional) | **USE** as discovery index; photos not drawings |
| DOE Commercial Prototype Building Models: Quick Service Restaurant | DOE/PNNL program; no explicit license statement on page | Direct zip (EnergyPlus IDF, 3.5 MB); no plan images, we render plan from IDF | 1 QSR shell × code editions | https://www.energycodes.gov/sites/default/files/2023-10/ASHRAE901_RestaurantFastFood_STD2019.zip · https://www.energycodes.gov/prototype-building-models · https://www.energycodes.gov/sites/default/files/2024-06/Commercial_Prototypes_ASHRAE901-2019AppGPRM.pdf | No | **CHECK**: geometry is useful, license statement missing |
| Smithsonian Open Access (NMAH drive-ins, diners) | CC0 where `usage.access == CC0` | api.si.edu (api.data.gov key; DEMO_KEY 10 req/h) | 49 "drive-in restaurant" images; 2,600 NMAH restaurant records | https://www.si.edu/object/drive-through-doughnut-shop:nmah_1282717 · https://si.edu/object/archives/components/sova-nmah-ac-0078-ref4333 · https://si.edu/object/archives/components/sova-nmah-ac-0922-ref601 | **Yes** (SMITHSONIAN_API_KEY) | **USE** once a key is added: historic drive-in and diner layouts |
| USDA school kitchen layout reports (NAL exhibit) | US federal work (1948-1966 USDA reports) | HTML + scan JPGs | a handful of historic kitchen plans | https://www.nal.usda.gov/exhibits/ipd/apronsandkitchens/items/show/110 · https://ageconsearch.umn.edu/record/313430/files/mrr753.pdf | No | **USE (small)** |
| FDA Food Code | Public domain | PDF | text only, no layout figures | https://www.fda.gov/food/fda-food-code/food-code-2022 | No | **SKIP** for visuals |

**Thin: yes, badly, for drawings.** Photos of drive-thrus and kitchens are plentiful; drawn site plans, BOH flow diagrams and queue layouts exist openly only as patent drawings. Gap ideas: render OSM/Overture footprints with drive-through lanes into schematic site plans; render the DOE QSR shell to plan; draw our own BOH flow and queue diagrams (editable draw.io/Mermaid) from patent and Access Board geometry and release CC0; Access Board counter and queue clearance figures.

## 4. Design

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| US Access Board ADA Standards figures | Public domain (guides page: "in the public domain… free to distribute") | 152 GIFs at `/images/ada-aba/standards/*.gif` with full alt-text captions; DWG zip (5.4 MB); PDF | ~150 standards figures + guide illustrations (signs ch. 7, routes ch. 4, counters) | https://www.access-board.gov/ada/ · https://www.access-board.gov/images/ada-aba/standards/ADA-AB11.gif · https://www.access-board.gov/files/ada/ada-aba-figures.zip | No | **USE**: clearances, signage mounting, reach ranges, in DWG |
| FHWA Standard Highway Signs (2024 release + 2009 interim) | US federal work | Zips of SVG/EPS/PDF per sign; 2024 zips 100-570 MB (link only), 2009 interim 207 small per-sign zips | thousands of sign glyphs | https://mutcd.fhwa.dot.gov/kno-shs_2024-release-status/index.htm · https://mutcd.fhwa.dot.gov/shsm_interim/index.htm · https://mutcd.fhwa.dot.gov/shsm_interim/zip_files/d04_02.zip | No | **USE** a curated dozen from the small 2009 zips |
| FAA AC 150/5360-12F Airport Signing and Graphics | US federal work | Single PDF (4.7 MB) | dozens of terminal wayfinding figures | https://www.faa.gov/documentLibrary/media/Advisory_Circular/150_5360_12f.pdf | No | **USE**: the best open wayfinding *system* document |
| Wikimedia Commons | Per-file | API | Interior_design 602 + 19 subcats; Signage 699 + 30; Wayfinding 61 + 5; no material-samples category | https://commons.wikimedia.org/wiki/Category:Interior_design · https://commons.wikimedia.org/wiki/Category:Signage · https://commons.wikimedia.org/wiki/Category:Wayfinding | No | **USE** |
| Openverse | Per-result | REST | interior design 240, material samples board 18 | https://api.openverse.org/v1/images/?q=interior%20design&license=cc0,by,by-sa | No | **USE** (photos) |
| Poly Haven models/textures | CC0 | API | furniture, lighting, appliances, 400+ PBR materials | https://api.polyhaven.com/assets?t=models&c=furniture · https://api.polyhaven.com/assets?t=textures | No | **USE** to compose material/finish boards ourselves |
| Met Museum Open Access | CC0 where `isPublicDomain` | REST, no key; `/v1.1/search` (the old `/v1/search` is retired) | thousands of ornament/interior drawings | https://collectionapi.metmuseum.org/public/collection/v1/objects/436535 · https://metmuseum.github.io/ | No | **USE** (historic interiors), low priority |
| Europeana | Per-item; `reusability=open` = CC0/PDM/BY/BY-SA | REST with key | interior design drawing 146, signage 348 | https://www.europeana.eu/item/0940435/_nhXd0q5 (PDM house plans) | **Yes** (free) | **USE** once a key is added |
| Smithsonian / Cooper Hewitt (CHNDM) | CC0-flagged records | api.si.edu (Cooper Hewitt's own API is dead) | 39k "sign" records (noisy) | https://www.si.edu/collections/cooper-hewitt | **Yes** | **USE** with key |
| NPS UniGuide sign standards, FTA wayfinding report | unverified / blocked to bots | — | — | — | — | **SKIP** |

**Thin: partly.** Signage vector assets and accessibility figures are rich; interiors as photos are plentiful. Wayfinding *systems* and material/finish boards are thin. Gap ideas: compose finish boards from CC0 Poly Haven textures and release CC0; derive wayfinding diagrams from SHS glyphs + ADA sign figures + FAA AC figures.

## 11. People movement

| Source | License (verified) | Access | Est. relevant items | 3 sample URLs | Key? | Verdict |
|---|---|---|---|---|---|---|
| Vadere | LGPL-3.0 (LICENSE) | GitLab API + raw | 350 `.scenario` JSON files; Demos: bus_station, supermarket, IntersectingPedStream, SocialDistancing, stairs | https://gitlab.lrz.de/vadere/vadere/-/raw/master/Scenarios/Demos/bus_station/scenarios/bus_station.scenario · …/supermarket/scenarios/Liddle_osm_v4.scenario · https://gitlab.lrz.de/api/v4/projects/vadere%2Fvadere/repository/tree?path=Scenarios/Demos | No | **USE**: scenarios render directly to layout diagrams (obstacles, sources, targets) |
| JuPedSim | LGPL-3.0 | git / raw | 10+ example geometries (WKT/OBJ: arena, double bottleneck, SiB2023 entrance, 5-floor office) + demo trajectories | https://raw.githubusercontent.com/PedestrianDynamics/jupedsim/master/examples/geometry/arena.wkt · https://github.com/PedestrianDynamics/jupedsim/tree/master/examples/geometry · https://github.com/PedestrianDynamics/jupedsim/tree/master/notebooks | No | **USE** |
| Pedestrian Dynamics Data Archive (FZ Jülich) | Wiki content CC BY 4.0; data "use with attribution", no per-dataset license text | HTML index → zips (HDF5/TXT trajectories) + setup PNGs | ~30 experiments incl. crowdqueue 2018, bottlenecks, corridors, entrances | https://ped.fz-juelich.de/da/doku.php?id=crowdqueue · https://ped.fz-juelich.de/da/doku.php?id=bottleneck1 · http://ped.fz-juelich.de/experiments/2018.01.23_Wuppertal_Entrance/data/2018crowdqueue/trajectories_hdf5.zip | No | **USE** (setup diagrams + rendered trajectory heatmaps); confirm data license by email if you redistribute raw data |
| Menge crowd simulator | Apache-2.0 | git | 31 scenario XMLs (4square, bottleneck, office, stadium, tradeshow, maze) | https://github.com/MengeCrowdSim/Menge/tree/master/examples/core · https://raw.githubusercontent.com/MengeCrowdSim/Menge/master/examples/core/tradeshow.xml | No | **USE** |
| UMANS | MIT | GitLab API | 100+ example XMLs (crossing angles × models) | https://gitlab.inria.fr/OCSR/UMANS · https://gitlab.inria.fr/api/v4/projects/OCSR%2FUMANS/repository/tree?path=examples&recursive=true | No | **USE** (few) |
| depthmapX (space syntax) | GPL-3.0 per README (no LICENSE file at root) | raw | 38 test files (gallery.dxf, barnsbury axial maps, rooms.dxf) | https://raw.githubusercontent.com/SpaceGroupUCL/depthmapX/master/testdata/gallery.dxf · https://github.com/SpaceGroupUCL/depthmapX/tree/master/testdata | No | **USE** (render VGA/axial ourselves) |
| FHWA STEP guide, PEDSAFE, Designing Sidewalks and Trails | US federal work (check photo credits) | Direct PDFs (fhwa.dot.gov works; highways.dot.gov blocks bots) | ~30 crossing/sidewalk figures | https://www.fhwa.dot.gov/innovation/everydaycounts/edc_5/docs/STEP-guide-improving-ped-safety.pdf · https://rosap.ntl.bts.gov/view/dot/42852/dot_42852_DS1.pdf · https://www.fhwa.dot.gov/environment/bicycle_pedestrian/publications/sidewalk2/index.cfm | No | **USE** |
| US Access Board figures (maneuvering, turning, routes) | Public domain | GIF/DWG | ~40 relevant | https://www.access-board.gov/ada/#ada-304 | No | **USE** |
| Gehl Institute Public Life Data Protocol | CC BY 4.0 | git | survey guides and templates | https://github.com/gehl-institute/pldp | No | **USE (small)** |
| MUTCD TA-28/29 (pedestrian detours in work zones) | US federal work | GIF | 2 | https://mutcd.fhwa.dot.gov/htm/2009/images/fig6h_28.gif | No | **USE** |
| Wikimedia Commons / Openverse | Per-file | API | Crowds 1,444 (photos); Crowd_simulation 5; SF pedestrian count maps CC BY 2.0 | https://commons.wikimedia.org/w/index.php?curid=52097967 · https://www.flickr.com/photos/24431382@N03/5998332650 | No | **USE** (few) |
| TRB HCM, TfL Pedestrian Comfort Guidance, NACTO, PEDSIM | copyright / unclear / no visuals | — | — | — | — | **SKIP** |

**Thin: yes for finished diagrams, no for inputs.** Open simulators and trajectory archives are rich; we render density heatmaps, flow fields and queue geometry ourselves under LGPL/Apache/MIT/CC BY.

## Summary

### Domains where open material is thin

| Domain | Thin subtypes | Plan |
|---|---|---|
| Construction | site logistics, phasing, real schedules | MUTCD + HAER erection sequences; compose logistics/phasing plans on PD HABS site plans; Gantt from Commons/Mermaid/draw.io |
| AEC | IFC models, coordination/clash views | buildingSMART CC BY IFCs; render plan/axon/clash views ourselves |
| QSR | every drawn subtype | patent drawings; render OSM/Overture drive-thru footprints to site plans; own BOH/queue diagrams released CC0 |
| Design | wayfinding systems, material boards | FAA AC 150/5360-12F; compose boards from CC0 textures |
| CV | deviation heatmaps, registration | rendered by us from USGS lidar + CC0 meshes (prototype already works) |
| 3D | Gaussian splats | all known samples are NC; train from CC0 renders if wanted |
| Maps | campus and portfolio maps | render from Overture/OSM + CC0 Protomaps style; FAA airport diagrams as drawn site plans |
| Landscape | modern planting/grading plans | HALS + CLRs; NPS eTIC needs a browser check; Olmsted Archives need a rights inquiry |
| Diagrams | governance tiers, RACI, hub-and-spoke as images | editable Mermaid block-beta / draw.io variants; federal org charts; Team Topologies |
| Workflow | service blueprints, value stream maps | 18F + OPL + own editable blueprints |
| People | finished flow/crowd diagrams | render from Vadere/JuPedSim/Jülich/Menge inputs |

### API keys that would unlock more (add to .env)

| Variable | Unlocks |
|---|---|
| `SMITHSONIAN_API_KEY` (api.data.gov, free) | Smithsonian Open Access 3D GLBs (CC0) and NMAH drive-in / diner / Cooper Hewitt sign records |
| `SKETCHFAB_TOKEN` | Downloading CC0 / CC BY models (search and thumbnails already work without it) |
| `HF_TOKEN` | Higher Hugging Face rate limits only; gated datasets stay excluded |
| `EUROPEANA_API_KEY` (free) | Europeana open-reuse historic interiors and plans |
| `PATENTSVIEW_API_KEY` (free) | Patent search by CPC class instead of a hand-picked patent list |
| `OPENVERSE_CLIENT_ID/SECRET` | Higher Openverse limits |

### Sources skipped and why
NC/ND or research-only: ScanNet, Matterport3D, Replica, HM3D, Semantic3D, Paris-Lille-3D, Toronto-3D, Cityscapes, ADE20K, CubiCasa5k, CVC-FP, Inria Gaussian splatting, Tanks and Temples, CyArk/Open Heritage 3D default, servicedesigntools.org, Stadia GL stylesheets, Uber Movement data, buildingSMART IFC4.3.x-sample-models (ND). Unclear license: Open IFC Model Repository, IfcOpenShell/files, ThatOpen/Speckle samples, ROBIN, Rent3D, SODA/MOCS/ACID, Mip-NeRF 360, nerfstudio data, workflowpatterns.com, NPS UniGuide, TfL comfort guidance, Dumbarton Oaks, Esri/NYC open data, Azure Architecture Center (not clonable to verify). AGPL: Ladybug Tools, Ultralytics. Proprietary: AWS icons, TOGAF/COBIT, TRB HCM, NACTO, PlantUML site examples. Needs sign-up: Roboflow Universe, OpenTopography (USGS S3 covers it), Olmsted Archives Flickr (all rights reserved label).
