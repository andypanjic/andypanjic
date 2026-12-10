"""Pedestrian Dynamics Data Archive (FZ Jülich, CC BY 4.0 wiki, data with attribution): experiment setup sketches + trajectory density heatmaps rendered by us."""
import io, logging, re, zipfile
from ..items import Candidate

SOURCE = "juelich_ped"
DOMAINS = ["people"]
WIKI = "https://ped.fz-juelich.de/da/doku.php"
log = logging.getLogger("reflib.juelich")
DEFAULT = [("crowdqueue", "queue-layout", "Queue formation experiments at an entrance: the open reference for queue geometry and density."),
           ("bottleneck1", "pedestrian-flow", "Bottleneck flow experiments (varying widths)."),
           ("entrance_semicircle", "queue-layout", "Semicircular waiting crowd in front of an entrance."),
           ("corridor_unidirectional", "pedestrian-flow", "Unidirectional corridor flow; fundamental diagram source.")]


def _heatmap(txt: bytes) -> bytes | None:
    import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rows = []
    for line in txt.decode("utf-8", "replace").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        if len(p) >= 4:
            try: rows.append((float(p[2]), float(p[3])))
            except ValueError: pass
    if len(rows) < 500:
        return None
    a = np.array(rows[:400000])
    fig = plt.figure(figsize=(5, 4), dpi=200); ax = fig.add_subplot(111)
    h = ax.hexbin(a[:, 0], a[:, 1], gridsize=60, cmap="magma", mincnt=1, bins="log"); fig.colorbar(h, label="trajectory samples (log)")
    ax.set_aspect("equal"); ax.set_axis_off(); b = io.BytesIO(); fig.savefig(b, format="png", bbox_inches="tight"); plt.close(fig); return b.getvalue()


def collect(ctx):
    cfg = ctx.cfg.source(SOURCE)
    for slug, subtype, note in [tuple(x) for x in cfg.get("experiments", [])] or DEFAULT:
        if ctx.remaining("people") <= 0:
            break
        page = f"{WIKI}?id={slug}"
        try:
            html = ctx.http.get_text(page)
        except Exception as e:  # noqa: BLE001
            log.warning("%s: %s", slug, e); continue
        title_m = re.search(r"<h1[^>]*>(?:<a[^>]*>)?([^<]+)", html); title = (title_m.group(1).strip() if title_m else slug)
        # setup sketch (first media image on the page)
        img = next((m for m in re.findall(r'(?:src|href)="(/da/lib/exe/fetch\.php\?[^"]*media=[^"]+\.(?:png|jpg))"', html)), None)
        if img:
            yield Candidate(title=f"Jülich experiment setup: {title}", domain="people", subtype=subtype, source_name="Pedestrian Dynamics Data Archive (FZ Jülich)", source_url=page,
                            license="CC-BY-4.0", author="Forschungszentrum Jülich, IAS-7", file_url="https://ped.fz-juelich.de" + img.replace("&amp;", "&"), format=img.rsplit(".", 1)[-1],
                            pattern="plan", scale="room", applies_to=["queuing", "circulation"], notes=note + " Setup sketch from the archive wiki (CC BY 4.0).")
        # one small trajectory txt zip -> density heatmap
        zips = [z for z in re.findall(r'href="(https?://ped\.fz-juelich\.de/experiments/[^"]+\.zip)"', html) if "txt" in z.lower() or "traj" in z.lower()]
        for z in zips[:1]:
            try:
                size = ctx.http.head_size(z)
                if size and size > 60 * 2**20:
                    continue
                zf = zipfile.ZipFile(io.BytesIO(ctx.http.get_bytes(z)))
                name = next((n for n in zf.namelist() if n.lower().endswith(".txt")), None)
                png = _heatmap(zf.read(name)) if name else None
            except Exception as e:  # noqa: BLE001
                log.warning("traj %s: %s", z, e); continue
            if png:
                yield Candidate(title=f"Jülich trajectory density: {title}", domain="people", subtype="pedestrian-flow", source_name="Pedestrian Dynamics Data Archive (FZ Jülich)", source_url=page + "#data",
                                license="CC-BY-4.0", author="Forschungszentrum Jülich, IAS-7", data=png, format="png", pattern="heatmap", scale="room", applies_to=["queuing", "circulation"],
                                notes="Hex-binned density of real pedestrian trajectories, rendered by reflib from the archive's data (cite the experiment DOI).",
                                attribution_text=f"Trajectory data: {title}, Pedestrian Dynamics Data Archive, Forschungszentrum Jülich, {page}; heatmap rendered by reflib")
